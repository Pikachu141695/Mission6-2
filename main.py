# 앱 시작점: 테이블 생성, 라우터 등록, 404 화면 연결
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.exception_handlers import http_exception_handler
from fastapi.staticfiles import StaticFiles
from starlette.exceptions import HTTPException

import models  # noqa: F401  모델을 불러와야 create_all이 테이블을 압니다.
from database import BASE_DIR, Base, engine
from routers import home_router, task_router
from services.task_service import TaskNotFound
from templating import templates


# 서버가 켜질 때 없는 테이블만 만듭니다. 이미 있는 테이블의 구조는 바꾸지 않습니다.
@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(engine)
    yield


app = FastAPI(title="할 일 관리", lifespan=lifespan)
app.mount("/static", StaticFiles(directory=BASE_DIR / "static"), name="static")
app.include_router(home_router.router)
app.include_router(task_router.router)


def not_found_page(request: Request):
    return templates.TemplateResponse(request, "not_found.html", status_code=404)


@app.exception_handler(TaskNotFound)
def handle_task_not_found(request: Request, error: TaskNotFound):
    return not_found_page(request)


# 없는 주소(/tasks/abc 등)도 같은 안내 화면을 보여 줍니다. 그 밖의 HTTP 오류는 상태만 전달합니다.
@app.exception_handler(HTTPException)
async def handle_http_error(request: Request, error: HTTPException):
    if error.status_code == 404:
        return not_found_page(request)
    return await http_exception_handler(request, error)
