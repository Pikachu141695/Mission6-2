# Pydantic 스키마: 폼 입력 검증(TaskForm)과 화면에 내보낼 값(TaskRead)
from datetime import date, datetime

from pydantic import BaseModel, ConfigDict, field_validator

TITLE_MAX = 100
CONTENT_MAX = 2000


class TaskForm(BaseModel):
    title: str
    content: str = ""
    due_date: date | None = None
    done: bool = False

    # mode="before": 타입 변환 전에 원본 문자열을 먼저 다듬고 검사합니다.
    @field_validator("title", mode="before")
    @classmethod
    def check_title(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("제목을 입력해 주세요.")
        if len(value) > TITLE_MAX:
            raise ValueError(f"제목은 {TITLE_MAX}자까지 입력할 수 있습니다.")
        return value

    # 브라우저는 줄바꿈을 \r\n으로 보내므로 \n으로 맞춘 뒤 길이를 셉니다.
    @field_validator("content", mode="before")
    @classmethod
    def check_content(cls, value: str) -> str:
        value = value.replace("\r\n", "\n").strip()
        if len(value) > CONTENT_MAX:
            raise ValueError(f"내용은 {CONTENT_MAX}자까지 입력할 수 있습니다.")
        return value

    # 빈 칸은 "마감일 없음"입니다.
    @field_validator("due_date", mode="before")
    @classmethod
    def check_due_date(cls, value: str) -> date | None:
        if not value:
            return None
        try:
            return date.fromisoformat(value)
        except ValueError:
            raise ValueError("마감일은 2026-12-31 같은 형식의 실제 날짜여야 합니다.") from None


# from_attributes=True 덕분에 ORM 객체의 속성을 읽어 바로 만들 수 있습니다.
class TaskRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    content: str
    due_date: date | None
    done: bool
    created_at: datetime
