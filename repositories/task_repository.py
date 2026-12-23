# 저장소: DB를 읽고 쓰는 코드는 이 파일에만 둡니다.
from sqlalchemy import select
from sqlalchemy.orm import Session

from models import Task


class TaskRepository:
    def __init__(self, db: Session):
        self.db = db

    # 최신 항목이 위에 오도록 id 역순으로 가져옵니다.
    def find_all(self, keyword: str = "") -> list[Task]:
        query = select(Task).order_by(Task.id.desc())
        if keyword:
            # autoescape=True: 검색어의 %와 _를 와일드카드가 아닌 글자로 취급합니다.
            query = query.where(Task.title.contains(keyword, autoescape=True))
        return list(self.db.scalars(query))

    def find_by_id(self, task_id: int) -> Task | None:
        return self.db.get(Task, task_id)

    # add 후 commit 해야 INSERT가 확정됩니다. refresh는 DB가 채운 값(id)을 다시 읽습니다.
    def add(self, task: Task) -> Task:
        self.db.add(task)
        self.db.commit()
        self.db.refresh(task)
        return task

    # 세션이 관리하는 객체는 속성을 바꾸고 commit만 하면 UPDATE가 실행됩니다.
    def save(self) -> None:
        self.db.commit()

    def delete(self, task: Task) -> None:
        self.db.delete(task)
        self.db.commit()
