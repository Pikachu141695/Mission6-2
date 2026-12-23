# 라우터: 요청 값을 받아 서비스에 넘기고, 화면을 그리거나 다른 주소로 보냅니다.
from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from sqlalchemy.orm import Session

from database import get_db
from services.task_service import InvalidForm, TaskService
from templating import templates

router = APIRouter(prefix="/tasks")

# 주소의 ?notice= 값은 정해 둔 문구로만 바꿉니다. 임의의 글이 화면에 나오지 않습니다.
NOTICES = {
    "created": "할 일을 등록했습니다.",
    "updated": "수정한 내용을 저장했습니다.",
    "deleted": "할 일을 삭제했습니다.",
}


def get_service(db: Session = Depends(get_db)) -> TaskService:
    return TaskService(db)


# 폼 필드를 한 곳에서 받습니다. 기본값이 ""라서 빈 칸도 서비스의 검증까지 도달합니다.
def read_form(
    title: str = Form(""),
    content: str = Form(""),
    due_date: str = Form(""),
    done: str = Form(""),
) -> dict:
    # 체크박스는 체크했을 때만 값이 전송됩니다.
    return {"title": title, "content": content, "due_date": due_date, "done": bool(done)}


# 303 See Other: 브라우저가 다음 요청을 GET으로 보냅니다(PRG).
def redirect(url: str) -> RedirectResponse:
    return RedirectResponse(url, status_code=303)


# 등록과 수정이 같은 템플릿을 씁니다. 오류가 있으면 400과 함께 입력값을 다시 채웁니다.
def render_form(request: Request, values: dict, task_id: int | None = None, errors=None):
    context = {"values": values, "task_id": task_id, "errors": errors or {}}
    status_code = 400 if errors else 200
    return templates.TemplateResponse(request, "tasks/form.html", context, status_code=status_code)


@router.get("", response_class=HTMLResponse)
def list_page(
    request: Request, q: str = "", notice: str = "", service: TaskService = Depends(get_service)
):
    context = {"tasks": service.list_tasks(q), "q": q.strip(), "notice": NOTICES.get(notice)}
    return templates.TemplateResponse(request, "tasks/list.html", context)


# /new는 /{task_id}보다 먼저 선언해야 "new"가 번호로 해석되지 않습니다.
@router.get("/new", response_class=HTMLResponse)
def new_page(request: Request):
    return render_form(request, {})


@router.post("")
def create(
    request: Request,
    data: dict = Depends(read_form),
    service: TaskService = Depends(get_service),
):
    try:
        task = service.create_task(data)
    except InvalidForm as error:
        return render_form(request, data, errors=error.errors)
    return redirect(f"/tasks/{task.id}?notice=created")


@router.get("/{task_id:int}", response_class=HTMLResponse)
def detail_page(
    request: Request, task_id: int, notice: str = "", service: TaskService = Depends(get_service)
):
    context = {"task": service.get_task(task_id), "notice": NOTICES.get(notice)}
    return templates.TemplateResponse(request, "tasks/detail.html", context)


@router.get("/{task_id:int}/edit", response_class=HTMLResponse)
def edit_page(request: Request, task_id: int, service: TaskService = Depends(get_service)):
    return render_form(request, service.get_task(task_id).model_dump(), task_id)


@router.post("/{task_id:int}/edit")
def update(
    request: Request,
    task_id: int,
    data: dict = Depends(read_form),
    service: TaskService = Depends(get_service),
):
    try:
        service.update_task(task_id, data)
    except InvalidForm as error:
        return render_form(request, data, task_id, error.errors)
    return redirect(f"/tasks/{task_id}?notice=updated")


# 삭제는 되돌릴 수 없으므로 확인 화면(GET)을 거쳐 POST로 지웁니다.
@router.get("/{task_id:int}/delete", response_class=HTMLResponse)
def delete_page(request: Request, task_id: int, service: TaskService = Depends(get_service)):
    context = {"task": service.get_task(task_id)}
    return templates.TemplateResponse(request, "tasks/delete.html", context)


@router.post("/{task_id:int}/delete")
def delete(task_id: int, service: TaskService = Depends(get_service)):
    service.delete_task(task_id)
    return redirect("/tasks?notice=deleted")
