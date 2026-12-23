# 서비스: 업무 규칙(검증, 존재 확인)을 담당합니다. HTTP나 SQL은 다루지 않습니다.
from pydantic import ValidationError
from sqlalchemy.orm import Session

from models import Task
from repositories.task_repository import TaskRepository
from schemas import TaskForm, TaskRead

# SQLite 정수의 최댓값. 이보다 큰 번호를 조회하면 오류가 나므로 미리 거릅니다.
MAX_ID = 2**63 - 1


class TaskNotFound(Exception):
    """해당 번호의 할 일이 없을 때"""


class InvalidForm(Exception):
    """입력값 검증에 실패했을 때. errors는 {필드 이름: 안내 문구}입니다."""

    def __init__(self, errors: dict[str, str]):
        super().__init__(errors)
        self.errors = errors


class TaskService:
    def __init__(self, db: Session):
        self.repository = TaskRepository(db)

    def list_tasks(self, keyword: str = "") -> list[TaskRead]:
        tasks = self.repository.find_all(keyword.strip())
        return [TaskRead.model_validate(task) for task in tasks]

    def get_task(self, task_id: int) -> TaskRead:
        return TaskRead.model_validate(self._find(task_id))

    def create_task(self, data: dict) -> TaskRead:
        form = self._validate(data)
        task = self.repository.add(Task(**form.model_dump()))
        return TaskRead.model_validate(task)

    # 없는 번호인지 먼저 확인하고, 그다음 입력값을 검사합니다.
    def update_task(self, task_id: int, data: dict) -> None:
        task = self._find(task_id)
        form = self._validate(data)
        for name, value in form.model_dump().items():
            setattr(task, name, value)
        self.repository.save()

    def delete_task(self, task_id: int) -> None:
        self.repository.delete(self._find(task_id))

    def _find(self, task_id: int) -> Task:
        task = self.repository.find_by_id(task_id) if 0 < task_id <= MAX_ID else None
        if task is None:
            raise TaskNotFound
        return task

    # Pydantic의 오류 목록을 화면에 보여 주기 쉬운 형태로 바꿉니다.
    def _validate(self, data: dict) -> TaskForm:
        try:
            return TaskForm.model_validate(data)
        except ValidationError as error:
            raise InvalidForm(
                {
                    str(item["loc"][0]): item["msg"].removeprefix("Value error, ")
                    for item in error.errors()
                }
            ) from None
