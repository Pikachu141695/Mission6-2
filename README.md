# Mission 6-2 · 게시판형 할 일 관리

FastAPI, SQLAlchemy, SQLite, Jinja2로 만든 서버 사이드 렌더링(SSR) 웹 서비스입니다. 할 일(Task) 하나의 모델에 대해 목록, 상세, 등록, 수정, 삭제를 합니다. 로그인과 모델 간 관계는 없습니다.

- 저장소: <https://github.com/Pikachu141695/Mission6-2>
- 필요한 버전: Python 3.10 이상
- 확인한 버전: Python 3.10, 3.13 (Linux)

## 실행 방법

프로젝트 폴더에서 실행합니다.

Windows PowerShell:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m uvicorn main:app --reload
```

`Activate.ps1` 실행이 차단되면 그 창에서만 `Set-ExecutionPolicy -Scope Process RemoteSigned`를 먼저 실행합니다.

macOS, Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m uvicorn main:app --reload
```

브라우저에서 <http://localhost:8000> 을 엽니다. 종료는 Ctrl+C입니다. `--reload`는 코드를 고치면 서버를 다시 시작하는 개발용 옵션입니다.

```bash
python check_db.py     # database.db에 저장된 행을 직접 출력
python -m unittest -v  # 임시 DB로 실제 서버를 띄워 시험 (database.db는 건드리지 않음)
```

## 화면과 경로

| 메서드 | 경로 | 하는 일 | 성공 응답 |
| --- | --- | --- | --- |
| GET | `/` | 홈 | 200 |
| GET | `/tasks?q=검색어` | 목록, 제목 검색 | 200 |
| GET | `/tasks/new` | 등록 폼 | 200 |
| POST | `/tasks` | 등록 | 303, 상세로 |
| GET | `/tasks/{id}` | 상세 | 200 |
| GET | `/tasks/{id}/edit` | 수정 폼 | 200 |
| POST | `/tasks/{id}/edit` | 수정 | 303, 상세로 |
| GET | `/tasks/{id}/delete` | 삭제 확인 | 200 |
| POST | `/tasks/{id}/delete` | 삭제 | 303, 목록으로 |

없는 번호나 없는 주소는 404와 "해당 데이터를 찾을 수 없습니다" 화면을 돌려줍니다. 입력값 검증에 실패하면 400과 함께 같은 폼을 다시 보여 줍니다.

## 구조

```text
main.py                 앱 생성, 테이블 생성, 라우터 등록, 404 처리
database.py             엔진, 세션(get_db), Base
templating.py           Jinja2 설정
schemas.py              Pydantic 스키마 (TaskForm, TaskRead)
models/task.py          ORM 모델
repositories/           DB 읽기와 쓰기
services/               검증, 존재 확인
routers/                요청과 응답, 화면 전환
templates/, static/     HTML과 CSS
check_db.py, tests/     DB 확인, 시험
```

### 데이터 모델 (`models/task.py`)

| 필드 | 타입 | 설명 |
| --- | --- | --- |
| `id` | 정수 | 기본 키. 지운 번호는 다시 쓰지 않음 |
| `title` | 문자열 | 필수, 100자까지 |
| `content` | 긴 문자열 | 선택, 2000자까지 |
| `due_date` | 날짜 | 선택 |
| `done` | 참/거짓 | 완료 여부 |
| `created_at` | 날짜와 시간 | 저장할 때 서버의 현재 시각 |

길이 제한은 `schemas.py`에서 검사합니다. SQLite는 `String(100)`의 길이를 강제하지 않으므로 DB에만 맡기면 더 긴 값도 저장됩니다.

## 요청이 흐르는 과정

등록(`POST /tasks`)을 예로 듭니다.

1. `routers/task_router.py`의 `read_form`이 `Form()`으로 폼 값을 꺼내 dict로 만들고, `create` 함수가 받습니다.
2. `get_service`가 `Depends(get_db)`로 받은 세션을 넣어 `TaskService`를 만듭니다.
3. `services/task_service.py`의 `create_task`가 `_validate`에서 `TaskForm`으로 검증합니다. 실패하면 `InvalidForm`을 던지고 저장소는 호출하지 않습니다.
4. `repositories/task_repository.py`의 `add`가 `db.add`, `commit`, `refresh`를 실행합니다. 이때 INSERT가 나갑니다.
5. 서비스가 ORM 객체를 `TaskRead`로 바꿔 돌려주고, 라우터는 303으로 상세 주소를 알려 줍니다.
6. 브라우저가 `GET /tasks/{id}`를 새로 보내면 `detail_page`가 `templates/tasks/detail.html`을 그립니다.

역할을 나눈 이유는 바뀌는 이유가 서로 다르기 때문입니다. DB를 바꾸면 주로 저장소를, 규칙을 바꾸면 서비스를, 화면 흐름을 바꾸면 라우터를 고칩니다. 라우터 한 함수에 모두 적으면 파일 수는 줄지만, 등록과 수정이 같은 검증을 각각 적게 되고 검증만 따로 시험하기 어렵습니다. 지금처럼 모델이 하나뿐인 크기에서는 `TaskService`의 조회 함수처럼 거의 전달만 하는 코드가 생기는 것이 단점입니다.

## GET과 POST

| 구분 | GET | POST |
| --- | --- | --- |
| 용도 | 조회 | 서버의 데이터를 바꾸는 요청 |
| 값이 실리는 곳 | 주소의 쿼리 문자열 | 요청 본문 |
| 새로고침, 북마크 | 반복해도 데이터가 그대로 | 다시 보내면 같은 작업이 한 번 더 일어날 수 있음 |
| 이 앱의 예 | 목록, 검색, 폼 화면, 삭제 확인 | 등록, 수정, 삭제 |

삭제를 GET 링크 하나로 만들면 브라우저의 미리 읽기나 검색 로봇이 링크를 여는 것만으로 데이터가 지워질 수 있습니다. 그래서 `GET /tasks/{id}/delete`는 확인 화면만 보여 주고, 실제 삭제는 그 화면의 POST 폼이 합니다. HTML 폼은 GET과 POST만 보낼 수 있어 PUT, DELETE 대신 `/edit`, `/delete` 경로를 썼습니다. JavaScript나 API 클라이언트를 쓴다면 `PUT /tasks/{id}`, `DELETE /tasks/{id}`로 설계할 수 있습니다.

POST라고 해서 안전한 것은 아닙니다. 본문도 HTTPS가 아니면 평문으로 전달됩니다.

## Form과 Pydantic

HTML 폼은 `application/x-www-form-urlencoded` 본문을 보냅니다. FastAPI는 `Form()`이 붙은 매개변수를 이 본문에서 꺼내며, 파싱에 `python-multipart`가 필요합니다. `Form()`을 빼면 문자열 매개변수는 쿼리 문자열에서 찾게 됩니다.

`read_form`의 모든 필드는 기본값이 `""`입니다. `Form(...)`처럼 필수로 선언하면 빈 칸은 FastAPI가 먼저 걸러 422 JSON을 돌려주므로, 안내 문구와 입력값이 있는 화면을 보여 줄 수 없습니다. 그래서 일단 문자열로 받고 `schemas.py`의 `TaskForm`에서 검사합니다.

- `title`: 앞뒤 공백을 없앤 뒤 비었는지, 100자를 넘는지 확인
- `content`: 줄바꿈 `\r\n`을 `\n`으로 바꾸고 2000자 확인
- `due_date`: 빈 값은 `None`, 그 밖에는 실제 날짜인지 확인

실패하면 `_validate`가 `{필드: 문구}`로 바꾸고, `render_form`이 사용자가 보낸 값을 다시 채워 400으로 응답합니다.

출력 쪽은 `TaskRead`를 씁니다. 라우터와 템플릿은 ORM 객체를 받지 않으므로, 세션이 닫힌 뒤의 지연 로딩 오류가 없고 모델에 내부용 칼럼이 생겨도 스키마에 적지 않으면 화면으로 나가지 않습니다. ORM 객체를 그대로 넘기면 코드는 짧아지지만 이 경계가 없어집니다. 직접 `if`문으로 검사하는 방법은 Pydantic 없이도 되지만, 타입 변환과 오류 모으기를 필드마다 손으로 써야 합니다.

템플릿은 Jinja2가 값을 자동으로 이스케이프합니다. 제목에 `<script>`를 넣어도 글자로 보입니다. `|safe`를 붙이면 이 보호가 꺼집니다.

## PRG (Post, Redirect, Get)

POST에 바로 HTML을 200으로 응답하면, 그 화면에서 F5를 눌렀을 때 브라우저가 같은 POST를 다시 보냅니다. 등록이라면 같은 할 일이 하나 더 생깁니다.

이 앱은 저장에 성공하면 `redirect()`가 303을 돌려줍니다. 브라우저의 마지막 요청은 GET이 되므로 F5는 상세나 목록을 다시 읽을 뿐입니다.

| 상태 코드 | 다음 요청 |
| --- | --- |
| 303 | GET으로 바꿔 보냄 |
| 307 | 메서드와 본문을 유지해 POST를 다시 보냄 |
| 302 | 브라우저는 보통 GET으로 바꾸지만 표준상 의미가 303만큼 분명하지 않음 |

`RedirectResponse`의 기본값은 307이라서 `status_code=303`을 지정하지 않으면 PRG가 되지 않습니다. 검증 실패는 저장한 것이 없으므로 리다이렉트하지 않고 폼을 바로 보여 줍니다. 그래야 입력값을 따로 보관하지 않아도 됩니다.

완료 안내는 `?notice=created`처럼 주소에 넣었습니다. 단순하지만 그 주소를 새로고침하면 안내가 다시 보입니다. 한 번만 보이게 하려면 세션이나 쿠키에 담는 방식(flash)이 필요합니다.

PRG는 저장 버튼을 빠르게 두 번 누르는 중복까지 막지는 못합니다. 그것까지 막으려면 폼에 일회용 토큰을 넣거나 DB에 유일 제약을 둡니다.

## ORM으로 CRUD 하기

ORM은 클래스를 테이블에, 객체를 행에 대응시킵니다. `Base.metadata.create_all`(`main.py`의 `lifespan`)이 `Task` 클래스를 보고 `tasks` 테이블을 만듭니다.

| 작업 | 코드 (`repositories/task_repository.py`) | 실행되는 SQL |
| --- | --- | --- |
| 생성 | `db.add(task)`, `db.commit()` | INSERT |
| 목록 | `db.scalars(select(Task).order_by(Task.id.desc()))` | SELECT ... ORDER BY id DESC |
| 검색 | `.where(Task.title.contains(keyword, autoescape=True))` | SELECT ... LIKE |
| 단건 | `db.get(Task, task_id)` | SELECT ... WHERE id = ? |
| 수정 | 객체의 속성을 바꾸고 `db.commit()` | UPDATE |
| 삭제 | `db.delete(task)`, `db.commit()` | DELETE |

수정에 별도의 update 호출이 없는 이유는 세션이 조회한 객체를 기억하고 있다가, commit할 때 바뀐 속성만 찾아 UPDATE를 만들기 때문입니다. `commit`을 빼면 세션이 닫히며 변경이 버려집니다.

세션은 `database.py`의 `get_db`가 요청마다 하나 만들고 끝나면 닫습니다. 전역 세션 하나를 함께 쓰면 한 요청의 실패나 미완료 변경이 다른 요청에 섞일 수 있습니다.

검색어는 SQL 문자열에 이어 붙이지 않고 바인딩 매개변수로 전달하므로 SQL 주입이 되지 않습니다. `autoescape=True`는 검색어의 `%`, `_`를 글자 그대로 찾게 합니다. 이 옵션이 없으면 `%` 검색이 모든 행에 일치합니다.

직접 SQL(`sqlite3`, `check_db.py` 방식)은 어떤 쿼리가 나가는지 눈에 보이고 세밀하게 조정하기 쉽습니다. 대신 행과 객체를 손으로 바꿔야 하고, 칼럼 이름을 문자열로 반복합니다. ORM은 그 반복을 줄이지만 어떤 SQL이 몇 번 실행되는지 숨기므로, 느릴 때는 `create_engine(..., echo=True)`로 확인해야 합니다.

## 실행 기록

아래는 Linux 시험 환경(Python 3.13)에서 빈 DB로 서버를 켜고 `curl`로 요청한 결과입니다. 응답은 상태 줄과 `location` 헤더만 남겼습니다.

```text
$ curl -s -i --data-urlencode 'title=미션 보고서 작성' -d due_date=2026-12-31 http://localhost:8000/tasks
HTTP/1.1 303 See Other
location: /tasks/1?notice=created
$ curl -s -i --data-urlencode 'title=50% 할인 확인' http://localhost:8000/tasks
HTTP/1.1 303 See Other
location: /tasks/2?notice=created
$ curl -s -i 'http://localhost:8000/tasks/1'
HTTP/1.1 200 OK
$ curl -s -i --data-urlencode 'title=미션 보고서 제출' -d due_date=2026-12-31 -d done=on http://localhost:8000/tasks/1/edit
HTTP/1.1 303 See Other
location: /tasks/1?notice=updated
$ curl -s -i -d title= http://localhost:8000/tasks
HTTP/1.1 400 Bad Request
$ curl -s -i 'http://localhost:8000/tasks?q=%25'
HTTP/1.1 200 OK
$ curl -s -i -X POST http://localhost:8000/tasks/2/delete
HTTP/1.1 303 See Other
location: /tasks?notice=deleted
$ curl -s -i http://localhost:8000/tasks/2
HTTP/1.1 404 Not Found
```

같은 실행의 서버 로그입니다.

```text
INFO:     Started server process [29073]
INFO:     Waiting for application startup.
INFO:     Application startup complete.
INFO:     Uvicorn running on http://127.0.0.1:8000 (Press CTRL+C to quit)
INFO:     127.0.0.1:33820 - "POST /tasks HTTP/1.1" 303 See Other
INFO:     127.0.0.1:33830 - "POST /tasks HTTP/1.1" 303 See Other
INFO:     127.0.0.1:33838 - "GET /tasks/1 HTTP/1.1" 200 OK
INFO:     127.0.0.1:33848 - "POST /tasks/1/edit HTTP/1.1" 303 See Other
INFO:     127.0.0.1:33850 - "POST /tasks HTTP/1.1" 400 Bad Request
INFO:     127.0.0.1:33864 - "GET /tasks?q=%25 HTTP/1.1" 200 OK
INFO:     127.0.0.1:33874 - "POST /tasks/2/delete HTTP/1.1" 303 See Other
INFO:     127.0.0.1:33878 - "GET /tasks/2 HTTP/1.1" 404 Not Found
INFO:     Shutting down
INFO:     Waiting for application shutdown.
INFO:     Application shutdown complete.
INFO:     Finished server process [29073]
```

### 홈 화면이 실제로 보내는 응답

같은 환경에서 새로 켠 서버에 `http://localhost:8000/`을 요청한 결과입니다. `<main>` 부분만 옮겼습니다.

```text
$ curl -s -i http://localhost:8000/
HTTP/1.1 200 OK
content-type: text/html; charset=utf-8

<h1>할 일 관리</h1>
<p>해야 할 일을 마감일과 함께 적어 두고, 끝냈는지 확인하는 작은 게시판입니다.</p>
<p class="actions">
  <a class="button" href="/tasks">할 일 목록 보기</a>
  <a class="button secondary" href="/tasks/new">새 할 일 등록</a>
</p>
```

앱의 목적을 설명하는 문장 하나와, 목록과 등록 화면으로 가는 링크 두 개가 나옵니다. 서버 로그에는 `"GET / HTTP/1.1" 200 OK`가 남습니다.

### 실행 화면

Linux의 Chromium에서 찍은 화면입니다. 할 일 두 건을 등록한 상태입니다.

| 홈 | 목록 |
| --- | --- |
| ![목적 설명과 버튼 두 개가 있는 홈 화면](docs/images/1-home.png) | ![할 일 두 건이 있는 목록 화면](docs/images/2-list.png) |

| 상세 | 수정 |
| --- | --- |
| ![모든 필드와 수정, 삭제, 목록 버튼이 있는 상세 화면](docs/images/3-detail.png) | ![기존 값이 채워진 수정 폼](docs/images/4-edit.png) |

## DB 확인 결과

위 요청을 마친 뒤 `python check_db.py`의 출력입니다. 수정한 값이 남아 있고 삭제한 2번은 없습니다.

```text
id | title | content | due_date | done | created_at
1 | '미션 보고서 제출' | '' | '2026-12-31' | 1 | '2026-12-23 06:55:37.818470'
총 1건
```

서버를 다시 켜도 데이터가 남는지는 `tests/test_app.py`의 `test_data_survives_restart`가 확인합니다.

## 설계를 바꾸면

| 바꾸는 것 | 달라지는 점 |
| --- | --- |
| DB 대신 리스트나 dict에 저장 | 서버를 다시 켜면 사라지고, 워커를 여러 개 띄우면 워커마다 내용이 다름 |
| 303 대신 307 | 상세 주소로 POST가 다시 가서 405 등의 오류가 남 |
| SSR 대신 JSON API와 SPA | 화면 전환이 부드럽고 모바일 앱과 API를 함께 쓸 수 있음. 대신 프런트엔드 코드, 클라이언트 검증, 상태 관리가 추가됨. 지금처럼 화면이 적고 입력 위주면 SSR이 단순함 |
| `done` 대신 상태 문자열 | 대기, 진행중, 완료처럼 늘릴 수 있지만 허용 값과 전이 규칙을 코드로 관리해야 함 |
| 삭제 대신 `deleted_at` 기록 | 복구할 수 있지만 모든 조회에 조건이 필요하고 행이 계속 쌓임 |
| `def` 라우트를 `async def`로 | 지금의 동기 DB 호출이 이벤트 루프를 막아 동시 요청이 느려짐. 비동기 드라이버와 `AsyncSession`까지 함께 바꿔야 함 |

### 모델 관계를 추가한다면

할 일을 분류(Category)로 묶는다고 가정합니다. 분류 하나에 할 일이 여러 개인 1:N 관계입니다.

```python
# models/category.py (새 파일)
class Category(Base):
    __tablename__ = "categories"
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(50), unique=True)
    tasks: Mapped[list["Task"]] = relationship(back_populates="category")

# models/task.py 에 추가. 외래 키는 "여러 개" 쪽인 Task에 둡니다.
category_id: Mapped[int | None] = mapped_column(ForeignKey("categories.id"), default=None)
category: Mapped["Category | None"] = relationship(back_populates="tasks")
```

| 고칠 곳 | 할 일 |
| --- | --- |
| `models/` | 위의 두 클래스. `models/__init__.py`에 `Category`를 등록해야 `create_all`이 테이블을 만듦 |
| `schemas.py` | `TaskForm`에 `category_id`, `TaskRead`에 `category_name` 추가 |
| `repositories/` | `CategoryRepository` 추가. `find_all`에 `selectinload(Task.category)`를 붙여 할 일마다 분류를 따로 조회하는 N+1을 막음 |
| `services/` | 고른 분류가 실제로 있는지 확인. 분류를 지울 때 할 일을 "분류 없음"으로 둘지, 삭제를 거부할지 규칙 결정 |
| `routers/`, `templates/` | 폼에 `<select name="category_id">`, 목록과 상세에 분류 이름 표시 |
| `database.py` | SQLite는 연결마다 `PRAGMA foreign_keys=ON`을 켜야 외래 키를 검사함 |
| 기존 DB | `create_all`은 있는 테이블에 칼럼을 더하지 않으므로 `ALTER TABLE`이나 Alembic이 필요. 연습용이면 `database.db`를 지우고 다시 만듦 |

라우터가 DB를 직접 다루지 않으므로 조회 방법은 저장소에서, 삭제 규칙은 서비스에서만 바뀝니다. 실제로 회원, 프로젝트, 할 일의 관계를 넣은 확장은 다음 미션인 [Mission6-3](https://github.com/Pikachu141695/Mission6-3)에 있습니다.

### SSR을 REST API로 바꾼다면

HTML 대신 JSON을 돌려주고, 화면은 별도의 프런트엔드가 그리는 구조입니다. 레이어를 나눠 두었기 때문에 주로 바깥쪽만 바뀝니다.

| 부분 | 바뀌는 정도 | 내용 |
| --- | --- | --- |
| `models/`, `repositories/`, `database.py` | 그대로 | 화면 형식을 모르는 코드 |
| `services/` | 그대로 | `TaskRead`를 돌려주고 `TaskNotFound`, `InvalidForm`을 던지는 방식을 유지 |
| `schemas.py` | 조금 | `TaskForm`을 요청 본문으로, `TaskRead`를 `response_model`로 사용 |
| `routers/` | 많이 | `Form()` 대신 JSON 본문. `TemplateResponse`와 `RedirectResponse` 제거 |
| `main.py` | 조금 | 404와 검증 오류를 HTML 대신 JSON으로 응답. 프런트엔드 주소가 다르면 CORS 설정 |
| `templates/`, `static/` | 제거 | 프런트엔드 프로젝트가 대신함 |

| 지금 (SSR) | REST API |
| --- | --- |
| `GET /tasks` → HTML | `GET /api/tasks` → 200, JSON 배열 |
| `POST /tasks` → 303 | `POST /api/tasks` → 201, 만든 할 일의 JSON |
| `POST /tasks/{id}/edit` → 303 | `PUT /api/tasks/{id}` → 200 |
| `POST /tasks/{id}/delete` → 303 | `DELETE /api/tasks/{id}` → 204 |
| `GET /tasks/new`, `/edit`, `/delete` 화면 | 없음. 프런트엔드가 그림 |
| 검증 실패 → 400과 폼 HTML | 422와 `detail` 목록 JSON (필드 위치와 문구) |

```python
@router.post("/api/tasks", response_model=TaskRead, status_code=201)
def create(form: TaskForm, service: TaskService = Depends(get_service)):
    return service.create_task(form.model_dump(mode="json"))
```

PRG는 브라우저의 폼 새로고침 문제를 푸는 방법이라 API에서는 필요 없습니다. 대신 프런트엔드가 저장 버튼의 중복 클릭, 로딩과 오류 표시를 맡습니다. 모바일 앱처럼 화면이 여러 종류일 때 유리하고, 지금처럼 화면이 하나면 SSR이 코드가 적습니다. 두 방식을 함께 두려면 같은 서비스를 쓰는 `routers/api_router.py`만 더하면 됩니다.

## 규모가 커질 때의 병목과 개선

| 병목 | 지금 코드 | 개선 |
| --- | --- | --- |
| 목록 | `find_all`이 모든 행을 읽어 한 화면에 그림 | `limit`, `offset`으로 페이지 나누기. 뒤 페이지까지 빨라야 하면 `id < 마지막 id` 방식 |
| 검색 | `LIKE '%검색어%'`는 앞이 `%`라 일반 인덱스를 쓰지 못하고 전체를 읽음 | SQLite FTS5나 검색 전용 엔진. 제목에 인덱스만 추가해서는 해결되지 않음 |
| 동시 쓰기 | SQLite는 한 번에 하나의 쓰기만 허용해, 쓰기가 몰리면 `database is locked`가 날 수 있음 | WAL 모드로 읽기와 쓰기의 충돌을 줄이고, 그래도 부족하면 PostgreSQL |
| 여러 서버 | DB가 한 컴퓨터의 파일 | 네트워크 DB로 옮김. 저장소 코드는 대부분 그대로이고 접속 주소와 `check_same_thread` 설정이 바뀜 |
| 구조 변경 | `create_all`은 기존 테이블을 바꾸지 않음 | Alembic으로 마이그레이션 |

## 한계

- 로그인과 권한이 없어 접속한 누구나 모든 할 일을 바꿀 수 있습니다. CSRF 방어도 없으므로 내 컴퓨터에서만 쓰는 용도입니다.
- 두 사람이 같은 항목을 동시에 수정하면 나중에 저장한 값이 앞의 것을 덮어씁니다. 버전 칼럼을 두면 감지할 수 있습니다.
- 페이지 나누기가 없습니다.
- SQLite의 `LIKE`는 영문만 대소문자를 구분하지 않습니다.
- 모델 구조를 바꾸면 `database.db`를 지우고 다시 만들어야 합니다(데이터도 지워집니다).
- `created_at`은 시간대 정보가 없는 서버의 현지 시각입니다.
