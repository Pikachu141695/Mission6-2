# Mission 6-2 · 게시판형 할 일 관리

브라우저에서 할 일을 쓰고, 보고, 고치고, 지우는 게시판형 웹 서비스입니다. 저장한 내용은 서버를 껐다 켜도 남고, 저장한 직후에 새로고침해도 같은 할 일이 두 번 생기지 않습니다.

## 한눈에 보기

| 항목 | 내용 |
| --- | --- |
| 만든 것 | 할 일(Task) 하나의 모델에 대해 목록, 상세, 등록, 수정, 삭제를 합니다. 로그인과 모델 간 관계는 없습니다. |
| 사용 기술 | FastAPI, SQLAlchemy, SQLite, Jinja2. 서버가 HTML을 만드는 서버 사이드 렌더링(SSR) 방식입니다. |
| 확인한 환경 | Linux의 Python 3.10, 3.11, 3.12, 3.13 (필요한 버전은 3.10 이상) |
| 필수 요구사항 | 필수 29개와 선택·권장 2개를 모두 충족 (화면, CRUD, PRG, 레이어 분리, SQLite 저장, 제약 사항) |
| 보너스 과제 | 3개 중 3개 완료: 제목 검색, 서버 검증, 수정과 삭제 화면 흐름 |
| 자동 시험 | 7개 모두 통과 |
| 저장소 | <https://github.com/Pikachu141695/Mission6-2> |

## 둘러보는 순서

위에서부터 차례로 누르면 화면, 저장, 검증, 구조 순서로 설명이 이어집니다.

| # | 볼 것 | 핵심 |
| --- | --- | --- |
| 1 | [실행 화면](#실행-화면) | 홈, 목록, 상세, 수정 화면입니다. 서버가 Jinja2 템플릿으로 HTML을 만들어 보냅니다. |
| 2 | [등록](#3-등록-폼과-저장-post-다음에-303) | 저장하면 화면을 바로 주지 않고 303으로 상세 주소를 알려 줍니다. 새로고침 중복을 막는 방법입니다. |
| 3 | [입력 검증](#7-입력-검증) | 빈 제목이나 없는 날짜는 400으로 막고 저장하지 않습니다. 적은 값은 폼에 남습니다. |
| 4 | [새로고침](#9-새로고침해도-한-번만-저장) | 저장한 뒤 새로고침해도 POST는 한 번뿐입니다. 서버 로그로 확인합니다. |
| 5 | [다시 켜기](#10-서버를-껐다-켜도-남는-데이터) | 서버를 껐다 켜도 목록이 남습니다. 메모리가 아니라 SQLite 파일에 저장하기 때문입니다. |
| 6 | [요청의 흐름](#요청이-흐르는-과정) | 라우터는 화면, 서비스는 규칙, 저장소는 DB를 맡습니다. 앱에서 DB를 읽고 쓰는 코드는 `task_repository.py`에만 있습니다. |
| 7 | [commit과 rollback](#11-테이블과-sql-commit과-rollback) | commit해야 저장이 확정되고, commit 없이 닫으면 되돌려집니다. 실제 SQL 로그로 보여 줍니다. |

### 짧은 시연

[실행 방법](#실행-방법)대로 가상환경을 만들어 켠 상태에서 시작합니다. `database.db`가 없는 처음 상태라면 번호가 1부터 나옵니다.

```bash
python -m pip install -r requirements.txt
python -m uvicorn main:app
```

브라우저에서 순서대로 합니다.

| 순서 | 할 일 | 보여야 하는 것 |
| --- | --- | --- |
| 1 | <http://localhost:8000> 열기 | 설명 한 문장과 버튼 두 개 |
| 2 | `새 할 일 등록`을 누르고 제목을 비운 채 `저장` | `제목을 입력해 주세요.` |
| 3 | 제목에 `장보기`를 적고 `저장` | 상세 화면과 `할 일을 등록했습니다.` |
| 4 | F5를 누른 뒤 위쪽의 `목록` 누르기 | 같은 상세 화면이 다시 나오고, 목록에는 `장보기` 한 건 |
| 5 | Ctrl+C로 서버를 끄고 다시 켠 뒤 목록 새로고침 | `장보기`가 그대로 있음 |
| 6 | 주소 끝을 `/tasks/999`로 바꾸기 | `해당 데이터를 찾을 수 없습니다` |

서버를 끄고 저장 파일과 시험을 확인합니다.

```bash
python check_db.py
python -m unittest -v
```

`check_db.py`는 `장보기` 한 줄과 `총 1건`을 출력하고, 시험은 `Ran 7 tests`와 `OK`를 출력합니다.

## 요구사항 달성표

과제에 적힌 요구사항을 옮기고, 실제 출력과 확인할 곳을 붙였습니다. O는 충족, △는 일부 충족, X는 하지 않은 것입니다.

### 화면과 기능

| 요구사항 | 달성 | 실제 결과 | 확인할 곳 |
| --- | --- | --- | --- |
| 홈 `GET /`: 앱 목적 1~2줄, 링크 2개 이상 | O | 설명 한 문장, `할 일 목록 보기`와 `새 할 일 등록` 링크 | [기록](#2-홈-화면이-실제로-보내는-응답), [코드](templates/home.html#L3-L9) |
| 관리 대상 하나(단일 모델), 필드 3~6개 | O | `Task` 하나, `id`와 `created_at`을 포함해 필드 6개 | [설명](#데이터-모델-modelstaskpy), [코드](models/task.py#L10-L20) |
| 홈, 목록, 상세, 등록, 수정의 5개 흐름 이상 | O | 5개 흐름에 삭제 확인과 안내 화면이 더 있음 | [경로](#화면과-경로), [화면](#실행-화면) |
| 목록 조회 | O | `<a href="/tasks/2">장보기</a>` | [기록](#5-목록과-검색), [코드](routers/task_router.py#L47-L52) |
| 단건 조회(상세)에 전체 필드 표시 | O | `<dt>작성일시</dt><dd>2026-12-24 05:06</dd>` 등 6개 모두 | [기록](#4-상세-화면), [코드](templates/tasks/detail.html#L4-L11) |
| 등록 | O | `location: /tasks/1?notice=created` | [기록](#3-등록-폼과-저장-post-다음에-303), [코드](routers/task_router.py#L61-L71) |
| 수정 | O | `location: /tasks/1?notice=updated` | [기록](#6-수정과-삭제), [코드](routers/task_router.py#L87-L98) |
| 삭제 | O | `location: /tasks?notice=deleted` | [기록](#6-수정과-삭제), [코드](routers/task_router.py#L101-L111) |
| 상세 화면에 수정, 삭제, 목록 링크 | O | `<a href="/tasks">목록으로</a>`와 수정, 삭제 버튼 | [기록](#4-상세-화면), [코드](templates/tasks/detail.html#L12-L16) |
| 없는 데이터 조회 시 안내 화면 | O | `해당 데이터를 찾을 수 없습니다`, 상태 `404` | [기록](#8-없는-데이터), [코드](main.py#L29-L43) |
| HTML Form에 입력 칸, 저장 버튼, 취소 링크 | O | `<button type="submit">저장</button>`, `<a href="/tasks">취소</a>` | [기록](#3-등록-폼과-저장-post-다음에-303), [코드](templates/tasks/form.html#L9-L29) |
| 등록과 수정은 POST, `Form()`으로 수신 | O | `method="post"`, `title: str = Form("")` | [기록](#3-등록-폼과-저장-post-다음에-303), [설명](#form과-pydantic), [코드](routers/task_router.py#L24-L32) |
| 등록, 수정, 삭제 뒤 `RedirectResponse`와 303 | O | `HTTP/1.1 303 See Other` | [기록](#3-등록-폼과-저장-post-다음에-303), [코드](routers/task_router.py#L35-L37) |
| 새로고침(F5)해도 중복 수행 없음 | O | 새로고침 뒤 로그에 저장한 POST는 한 줄, 상세 GET은 두 줄 | [기록](#9-새로고침해도-한-번만-저장), [설명](#prg-post-redirect-get) |
| 모든 주요 화면은 `TemplateResponse`(SSR) | O | 공통 틀 `base.html`을 뺀 화면 템플릿 6개를 모두 `TemplateResponse`로 출력 | [기록](#12-구조와-의존성-확인) |

### 실행, 구조, 저장

| 요구사항 | 달성 | 실제 결과 | 확인할 곳 |
| --- | --- | --- | --- |
| 가상환경 생성, 필수 패키지 5개 설치 | O | `Successfully installed` 줄에 5개 패키지가 모두 있음 | [기록](#1-설치와-서버-시작), [방법](#실행-방법) |
| `http://localhost:8000` 실행, 로그로 기동 확인 | O | `Uvicorn running on http://127.0.0.1:8000 (Press CTRL+C to quit)` | [기록](#14-8000번-포트의-요청과-서버-로그) |
| `routers/`, `services/`, `repositories/`, `models/` 분리 | O | 네 폴더에 각각 코드 파일이 있음 | [기록](#12-구조와-의존성-확인), [설명](#구조) |
| 라우터는 요청과 응답, 서비스는 규칙, 저장소는 DB | O | `db.`와 `select(`는 저장소 파일에만 있음 | [기록](#12-구조와-의존성-확인), [코드](services/task_service.py#L25-L50) |
| 템플릿은 `templates/` 아래 | O | `templates/tasks/detail.html` 등 | [기록](#12-구조와-의존성-확인) |
| `requirements.txt`에 의존성 명시 | O | 필수 패키지 5개와 버전 범위 | [코드](requirements.txt) |
| SQLite와 SQLAlchemy로 저장, 메모리 저장 아님 | O | `CREATE TABLE tasks (`, 다시 켠 뒤에도 목록에 남음 | [테이블](#11-테이블과-sql-commit과-rollback), [유지 기록](#10-서버를-껐다-켜도-남는-데이터), [코드](database.py#L9-L17) |
| ORM `Session`을 `Depends`로 주입 | O | `db: Session = Depends(get_db)` | [코드](database.py#L24-L27), [주입](routers/task_router.py#L19-L21) |
| `database.db` 생성, Python 스크립트로 확인 | O | 서버를 켜면 `database.db`가 생기고, `check_db.py`가 저장된 행과 `총 1건`을 출력 | [생성](#1-설치와-서버-시작), [확인](#db-확인-결과), [코드](check_db.py#L8-L24) |

### 제출물과 제약 사항

| 요구사항 | 달성 | 실제 결과 | 확인할 곳 |
| --- | --- | --- | --- |
| 전체 소스 코드와 실행 방법 README | O | 가상환경 생성, 패키지 설치, 서버 실행 순서가 있음 | [방법](#실행-방법) |
| (선택) 주요 화면 스크린샷 | O | 홈, 목록, 상세, 수정 4장 | [화면](#실행-화면) |
| 허용한 5개 패키지 범위에서만 사용 | O | `pydantic`, `starlette`는 FastAPI와 함께 설치됨 | [설치](#1-설치와-서버-시작), [import](#12-구조와-의존성-확인) |
| Python 3.10 이상 | O | 3.10, 3.11, 3.12, 3.13에서 시험 통과 | [기록](#13-자동-시험) |
| 로그인, 권한, 인증은 구현하지 않음 | O | `password`, `login` 검색 결과 없음 | [기록](#12-구조와-의존성-확인) |
| 모델 간 관계는 구현하지 않음 | O | `relationship(`, `ForeignKey` 검색 결과 없음 | [기록](#12-구조와-의존성-확인) |
| 권장: ORM 객체 대신 Pydantic 스키마로 분리 | O | 서비스가 `TaskRead.model_validate(task)`로 바꿔 돌려줌 | [코드](services/task_service.py#L29-L39), [스키마](schemas.py#L48-L57) |

### 보너스 과제

| 요구사항 | 달성 | 실제 결과 | 확인할 곳 |
| --- | --- | --- | --- |
| 검색: 쿼리 파라미터와 `filter`, `like` | O | `q=%`로 찾으면 `50% 할인 확인` 한 건 | [기록](#5-목록과-검색), [코드](repositories/task_repository.py#L12-L18) |
| 검증: 필수값이 비면 저장하지 않고 안내 | O | `제목을 입력해 주세요.`, 상태 `400` | [기록](#7-입력-검증), [코드](schemas.py#L16-L25) |
| 수정과 삭제 UX 개선 | O | 상세의 버튼, 삭제 확인 화면, `할 일을 삭제했습니다.` 안내 | [기록](#6-수정과-삭제), [확인 화면](templates/tasks/delete.html#L5-L11), [안내 문구](routers/task_router.py#L12-L17) |

## 과제 목표별 설명

| 과제 목표 | 한 문장 답 | 자세히 |
| --- | --- | --- |
| 라우터, 서비스, 저장소, 템플릿으로 흐르는 과정 | 라우터가 값을 받아 서비스에 넘기고, 서비스가 저장소로 DB를 읽고 쓰면, 라우터가 결과로 화면을 만듭니다. | [흐름](#요청이-흐르는-과정) |
| GET과 POST의 차이와 분리해서 쓰는 이유 | GET은 읽고 POST는 데이터를 바꾸므로, 나눠야 주소를 열거나 새로고침한 것만으로 데이터가 바뀌지 않습니다. | [GET과 POST](#get과-post) |
| 폼 입력값이 Form과 Pydantic으로 다뤄지는 과정 | 폼이 보낸 값을 `Form()` 매개변수가 문자열로 꺼내고, `TaskForm`이 다듬고 검사해 날짜 같은 타입으로 바꿉니다. | [Form](#form과-pydantic) |
| PRG 패턴을 적용해야 하는 이유 | POST에 바로 화면을 주면 새로고침이 저장을 반복하지만, 303으로 보내면 조회만 다시 합니다. | [PRG](#prg-post-redirect-get) |
| ORM으로 단일 모델 CRUD가 동작하는 원리 | `Task` 클래스가 `tasks` 테이블이 되고, 저장소가 세션에 `add`, `delete`, `commit`을 부르면 SQL이 실행됩니다. | [ORM](#orm으로-crud-하기), [SQL 로그](#11-테이블과-sql-commit과-rollback) |

## 자주 묻는 질문

### 파일 하나에 다 써도 되는데 왜 라우터, 서비스, 저장소로 나눴나요?

한 파일에 써도 동작은 하지만, 등록과 수정이 같은 검증과 DB 코드를 각각 적게 되고 규칙 하나를 고칠 때 화면 처리까지 읽어야 합니다. 지금은 라우터에 DB를 읽고 쓰는 코드가 없고, 서비스와 저장소는 FastAPI를 불러오지 않습니다. 대신 모델이 하나뿐이라 `list_tasks`처럼 거의 전달만 하는 코드가 생기는 것은 단점입니다. ([기록](#12-구조와-의존성-확인))

### commit을 빼면 어떻게 되고, rollback은 언제 일어나나요?

commit하지 않은 변경은 DB에 확정되지 않습니다. 이 코드는 `rollback()`을 직접 부르지 않고, 요청이 끝나 `get_db`가 세션을 닫을 때 commit하지 않은 트랜잭션(한 묶음의 DB 작업)이 되돌려집니다. 읽기만 해도 SQL 로그에는 `ROLLBACK`이 남지만 지워지는 것은 없습니다. 검증에 실패한 저장은 DB에 쓰기 전에 멈추므로 되돌릴 변경이 없습니다. ([SQL 로그](#11-테이블과-sql-commit과-rollback))

### 검증에 실패하면 왜 리다이렉트하지 않고 폼을 바로 보여 주나요?

저장한 것이 없어 새로고침해도 중복 저장이 생기지 않기 때문입니다. 바로 그리면 방금 적은 값과 안내 문구를 따로 보관하지 않고 그대로 채울 수 있습니다. 성공은 303, 입력 오류는 400이라 서버 로그만 봐도 둘을 구분합니다. ([코드](routers/task_router.py#L61-L71))

### 빈 칸 검사를 왜 브라우저나 `Form(...)`에 맡기지 않나요?

브라우저 검사는 요청을 직접 보내면 건너뛸 수 있어 서버에서 검사하고, 폼의 `novalidate`로 브라우저 검사는 끕니다. `Form(...)`으로 필수라고 선언하면 빈 칸을 FastAPI가 먼저 막고 422 JSON을 돌려주므로 안내 화면을 보여 줄 수 없습니다. 그래서 라우터는 문자열로 받고, 규칙은 `schemas.py`의 `TaskForm`에 두고 서비스가 호출합니다. ([코드](schemas.py#L10-L45))

### 분류처럼 1:N 관계를 넣으면 어떻게 저장하고 보여 주나요?

지금 코드에는 관계가 없습니다. 과제에서 관계를 다음 단계로 정했기 때문입니다. 분류 하나에 할 일 여러 개를 넣는다면 `tasks` 테이블에 `category_id` 외래 키(다른 표의 행 번호)를 두고, 폼에서는 선택 상자로 고르고 목록과 상세에는 분류 이름을 보여 줍니다. ([설계](#모델-관계를-추가한다면))

### SQLite를 PostgreSQL로 바꾸려면 무엇을 고치나요?

접속 주소는 환경 변수 `DATABASE_URL`로 바꿀 수 있지만 그것만으로는 켜지지 않습니다. SQLite 전용인 `check_same_thread` 설정을 빼고, PostgreSQL 접속 패키지를 더 설치해야 합니다. 검색은 대소문자를 구분하게 되므로 `icontains`로 바꾸고, SQLite 파일을 직접 읽는 `check_db.py`도 고쳐야 합니다. ([확인 결과](#postgresql로-바꾼다면))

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

## 실행 기록

번호가 붙은 기록 가운데 2번과 14번을 뺀 나머지는 2026-12-24에 Ubuntu 24.04.5 LTS, Python 3.13.18에서 코드를 새로 내려받아 만들었습니다. 서버는 8162 포트로 켰습니다. 긴 출력은 명령에 적은 `grep`, `tail`, `sed`, `cut`으로 필요한 줄만 남겼습니다.

### 실행 화면

Linux의 Chromium에서 찍은 화면입니다. 할 일 두 건을 등록한 상태입니다.

| 홈 | 목록 |
| --- | --- |
| ![목적 설명과 버튼 두 개가 있는 홈 화면](docs/images/1-home.png) | ![할 일 두 건이 있는 목록 화면](docs/images/2-list.png) |

| 상세 | 수정 |
| --- | --- |
| ![모든 필드와 수정, 삭제, 목록 버튼이 있는 상세 화면](docs/images/3-detail.png) | ![기존 값이 채워진 수정 폼](docs/images/4-edit.png) |

### 1. 설치와 서버 시작

가상환경을 만들고 `requirements.txt`를 설치합니다. `pydantic`과 `starlette`는 FastAPI가 필요로 해서 함께 설치됩니다.

```text
$ grep PRETTY_NAME /etc/os-release
PRETTY_NAME="Ubuntu 24.04.5 LTS"
$ python3 --version
Python 3.13.18
$ python3 -m venv .venv
$ source .venv/bin/activate
$ python -m pip install -r requirements.txt | tail -n 1
Successfully installed MarkupSafe-3.0.4 annotated-doc-0.0.7 annotated-types-0.8.0 anyio-4.16.0 click-8.5.1 fastapi-0.168.4 h11-0.16.0 idna-3.22 jinja2-3.1.6 opentelemetry-api-1.46.2 pydantic-2.14.4 pydantic-core-2.50.5 python-multipart-0.0.37 sqlalchemy-2.1.10 starlette-1.11.2 typing-extensions-4.16.0 typing-inspection-0.4.5 uvicorn-0.58.0
$ python -m pip show fastapi | grep Requires
Requires: annotated-doc, anyio, opentelemetry-api, pydantic, starlette, typing-extensions, typing-inspection
```

서버를 켜기 전에는 DB 파일이 없고, 켠 뒤에는 프로젝트 폴더에 `database.db`가 생깁니다. 서버는 뒤에서 켜 두고 로그는 `server.log`에 모았습니다.

```text
$ ls *.db
ls: cannot access '*.db': No such file or directory
$ python -m uvicorn main:app --port 8162 > server.log 2>&1 &
[1] 5821
$ SERVER=$!; sleep 3
$ cat server.log
INFO:     Started server process [5821]
INFO:     Waiting for application startup.
INFO:     Application startup complete.
INFO:     Uvicorn running on http://127.0.0.1:8162 (Press CTRL+C to quit)
$ ls *.db
database.db
```

### 2. 홈 화면이 실제로 보내는 응답

[14번](#14-8000번-포트의-요청과-서버-로그)과 같은 환경(Linux, Python 3.13)에서 새로 켠 서버에 `http://localhost:8000/`을 요청한 결과입니다. `<main>` 부분만 옮겼습니다.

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

### 3. 등록 폼과 저장 (POST 다음에 303)

등록 폼은 `method="post"`이고 입력 칸, 완료 체크 상자, 저장 버튼, 취소 링크가 있습니다.

```text
$ curl -s http://localhost:8162/tasks/new | sed -n '/<form/,/<\/form>/p' | grep -v -e '<!--' -e '^ *$'
<form class="edit" method="post" action="/tasks" novalidate>
  <label for="title">제목 (필수)</label>
  <input id="title" name="title" value="">
  <label for="content">내용</label>
  <textarea id="content" name="content" rows="6"></textarea>
  <label for="due_date">마감일</label>
  <input id="due_date" name="due_date" type="date" value="">
  <label class="check"><input type="checkbox" name="done" value="on" > 완료</label>
  <p class="actions">
    <button type="submit">저장</button>
    <a href="/tasks">취소</a>
  </p>
</form>
```

세 건을 저장합니다. 응답은 화면이 아니라 303과 새로 만든 상세 주소입니다.

```text
$ curl -s -i --data-urlencode 'title=발표 자료 만들기' --data-urlencode 'content=목차부터 정리' -d due_date=2026-12-30 http://localhost:8162/tasks | grep -iE '^(HTTP|location)'
HTTP/1.1 303 See Other
location: /tasks/1?notice=created
$ curl -s -i --data-urlencode 'title=장보기' http://localhost:8162/tasks | grep -iE '^(HTTP|location)'
HTTP/1.1 303 See Other
location: /tasks/2?notice=created
$ curl -s -i --data-urlencode 'title=50% 할인 확인' http://localhost:8162/tasks | grep -iE '^(HTTP|location)'
HTTP/1.1 303 See Other
location: /tasks/3?notice=created
```

### 4. 상세 화면

번호, 제목, 내용, 마감일, 상태, 작성일시가 모두 나오고 수정, 삭제, 목록 링크가 있습니다. 주소의 `notice=created` 때문에 완료 안내가 위에 보입니다.

```text
$ curl -s 'http://localhost:8162/tasks/1?notice=created' | sed -n '/<main>/,/<\/main>/p' | grep -v '^ *$'
  <main>
    <p class="notice">할 일을 등록했습니다.</p>
<h1>발표 자료 만들기</h1>
<dl>
  <dt>번호</dt><dd>1</dd>
  <dt>내용</dt><dd class="content">목차부터 정리</dd>
  <dt>마감일</dt><dd>2026-12-30</dd>
  <dt>상태</dt><dd><span class="badge ">미완료</span></dd>
  <dt>작성일시</dt><dd>2026-12-24 05:06</dd>
</dl>
<p class="actions">
  <a class="button" href="/tasks/1/edit">수정</a>
  <a class="button danger" href="/tasks/1/delete">삭제</a>
  <a href="/tasks">목록으로</a>
</p>
  </main>
```

### 5. 목록과 검색

목록은 새로 만든 것이 위에 옵니다. `q=%` 검색은 `%`라는 글자가 든 제목만 찾습니다.

```text
$ curl -s http://localhost:8162/tasks | grep -o '<a href="/tasks/[0-9]*">[^<]*</a>'
<a href="/tasks/3">50% 할인 확인</a>
<a href="/tasks/2">장보기</a>
<a href="/tasks/1">발표 자료 만들기</a>
$ curl -s -G --data-urlencode 'q=장보' http://localhost:8162/tasks | grep -o '<a href="/tasks/[0-9]*">[^<]*</a>'
<a href="/tasks/2">장보기</a>
$ curl -s -G --data-urlencode 'q=%' http://localhost:8162/tasks | grep -o '<a href="/tasks/[0-9]*">[^<]*</a>'
<a href="/tasks/3">50% 할인 확인</a>
$ curl -s -G --data-urlencode 'q=없는말' http://localhost:8162/tasks | grep '<p>'
<p>"없는말"이(가) 제목에 들어간 할 일이 없습니다.</p>
```

### 6. 수정과 삭제

수정 폼에는 저장된 값이 채워져 있습니다. 삭제는 GET으로 확인 화면을 먼저 보여 주고 POST로 지웁니다. 마지막 `check_db.py`에는 수정한 1번이 바뀌어 있고 지운 3번은 없습니다.

```text
$ curl -s http://localhost:8162/tasks/1/edit | grep -E '<input|<textarea'
  <input id="title" name="title" value="발표 자료 만들기">
  <textarea id="content" name="content" rows="6">목차부터 정리</textarea>
  <input id="due_date" name="due_date" type="date" value="2026-12-30">
  <label class="check"><input type="checkbox" name="done" value="on" > 완료</label>
$ curl -s -i --data-urlencode 'title=발표 자료 제출' --data-urlencode 'content=목차부터 정리' -d due_date=2026-12-30 -d done=on http://localhost:8162/tasks/1/edit | grep -iE '^(HTTP|location)'
HTTP/1.1 303 See Other
location: /tasks/1?notice=updated
$ curl -s http://localhost:8162/tasks/3/delete | grep -E '<p>|<form|<button|취소'
<p><strong>50% 할인 확인</strong> (번호 3)을(를) 삭제할까요? 삭제하면 되돌릴 수 없습니다.</p>
<form method="post" action="/tasks/3/delete">
    <button class="danger" type="submit">삭제</button>
    <a href="/tasks/3">취소</a>
$ curl -s -i -X POST http://localhost:8162/tasks/3/delete | grep -iE '^(HTTP|location)'
HTTP/1.1 303 See Other
location: /tasks?notice=deleted
$ python check_db.py
id | title | content | due_date | done | created_at
1 | '발표 자료 제출' | '목차부터 정리' | '2026-12-30' | 1 | '2026-12-24 05:06:01.874172'
2 | '장보기' | '' | None | 0 | '2026-12-24 05:06:02.011428'
총 2건
```

### 7. 입력 검증

빈 제목, 없는 날짜(2월 30일), 101자 제목, 빈 제목으로 수정하기는 모두 400입니다. 적은 값(`memo`, `2026-02-30`)은 폼에 남습니다. 마지막 `check_db.py`를 보면 늘거나 바뀐 행이 없습니다.

```text
$ curl -s -w '\n%{http_code}\n' --data-urlencode 'title=   ' -d content=memo http://localhost:8162/tasks | grep -E 'class="error"|name="content"|^[0-9]{3}$'
<p class="error">입력값을 확인해 주세요. 아직 저장하지 않았습니다.</p>
  <p class="error">제목을 입력해 주세요.</p>
  <textarea id="content" name="content" rows="6">memo</textarea>
400
$ curl -s -w '\n%{http_code}\n' -d title=report -d due_date=2026-02-30 http://localhost:8162/tasks | grep -E 'class="error"|name="due_date"|^[0-9]{3}$'
<p class="error">입력값을 확인해 주세요. 아직 저장하지 않았습니다.</p>
  <input id="due_date" name="due_date" type="text" value="2026-02-30">
  <p class="error">마감일은 2026-12-31 같은 형식의 실제 날짜여야 합니다.</p>
400
$ curl -s -w '\n%{http_code}\n' -d "title=$(printf 'a%.0s' {1..101})" http://localhost:8162/tasks | grep -E 'class="error"|^[0-9]{3}$'
<p class="error">입력값을 확인해 주세요. 아직 저장하지 않았습니다.</p>
  <p class="error">제목은 100자까지 입력할 수 있습니다.</p>
400
$ curl -s -w '\n%{http_code}\n' -d title= http://localhost:8162/tasks/1/edit | grep -E 'class="error"|^[0-9]{3}$'
<p class="error">입력값을 확인해 주세요. 아직 저장하지 않았습니다.</p>
  <p class="error">제목을 입력해 주세요.</p>
400
$ python check_db.py
id | title | content | due_date | done | created_at
1 | '발표 자료 제출' | '목차부터 정리' | '2026-12-30' | 1 | '2026-12-24 05:06:01.874172'
2 | '장보기' | '' | None | 0 | '2026-12-24 05:06:02.011428'
총 2건
```

### 8. 없는 데이터

지운 3번, 없는 번호, 숫자가 아닌 주소는 모두 404와 같은 안내 화면입니다.

```text
$ curl -s -w '\n%{http_code}\n' http://localhost:8162/tasks/3 | grep -E '<h1>|^[0-9]{3}$'
<h1>해당 데이터를 찾을 수 없습니다</h1>
404
$ curl -s -w '\n%{http_code}\n' http://localhost:8162/tasks/999/edit | grep -E '<h1>|^[0-9]{3}$'
<h1>해당 데이터를 찾을 수 없습니다</h1>
404
$ curl -s -w '\n%{http_code}\n' http://localhost:8162/tasks/abc | grep -E '<h1>|^[0-9]{3}$'
<h1>해당 데이터를 찾을 수 없습니다</h1>
404
```

### 9. 새로고침해도 한 번만 저장

`-L`은 303이 알려 준 주소를 따라가는 옵션이고, 마지막 요청은 GET이 됩니다. 그 주소를 두 번 더 요청해도(새로고침과 같은 요청) 저장된 행은 3건 그대로입니다.

```text
$ curl -s -L -o /dev/null -w '%{method} %{url_effective} %{http_code}\n' --data-urlencode 'title=새로고침 시험' http://localhost:8162/tasks
GET http://localhost:8162/tasks/4?notice=created 200
$ curl -s -o /dev/null -w '%{http_code}\n' 'http://localhost:8162/tasks/4?notice=created'
200
$ curl -s -o /dev/null -w '%{http_code}\n' 'http://localhost:8162/tasks/4?notice=created'
200
$ python check_db.py | tail -n 1
총 3건
```

아래는 Chrome 159 브라우저에서 [짧은 시연](#짧은-시연)의 순서대로 진행했을 때의 서버 로그 중 `/tasks` 줄입니다. 빈 제목은 400, `장보기` 저장은 303입니다. 이어서 새로고침했지만 POST는 다시 가지 않고 상세 GET만 한 번 더 갔습니다.

```text
$ grep ' /tasks' server.log
INFO:     127.0.0.1:60892 - "GET /tasks/new HTTP/1.1" 200 OK
INFO:     127.0.0.1:60892 - "POST /tasks HTTP/1.1" 400 Bad Request
INFO:     127.0.0.1:60892 - "POST /tasks HTTP/1.1" 303 See Other
INFO:     127.0.0.1:60892 - "GET /tasks/1?notice=created HTTP/1.1" 200 OK
INFO:     127.0.0.1:60892 - "GET /tasks/1?notice=created HTTP/1.1" 200 OK
INFO:     127.0.0.1:60892 - "GET /tasks HTTP/1.1" 200 OK
INFO:     127.0.0.1:60902 - "GET /tasks HTTP/1.1" 200 OK
INFO:     127.0.0.1:60902 - "GET /tasks/999 HTTP/1.1" 404 Not Found
```

### 10. 서버를 껐다 켜도 남는 데이터

서버를 끄면 요청이 실패합니다(`000`은 응답이 없다는 뜻). 다시 켜면 앞에서 저장하고 수정한 내용이 그대로 나옵니다.

```text
$ kill $SERVER; sleep 2
$ curl -s -o /dev/null -w '%{http_code}\n' http://localhost:8162/tasks
000
$ python -m uvicorn main:app --port 8162 > server2.log 2>&1 &
[1] 5888
$ SERVER=$!; sleep 3
$ curl -s http://localhost:8162/tasks | grep -o '<a href="/tasks/[0-9]*">[^<]*</a>'
<a href="/tasks/4">새로고침 시험</a>
<a href="/tasks/2">장보기</a>
<a href="/tasks/1">발표 자료 제출</a>
$ cat server2.log
INFO:     Started server process [5888]
INFO:     Waiting for application startup.
INFO:     Application startup complete.
INFO:     Uvicorn running on http://127.0.0.1:8162 (Press CTRL+C to quit)
INFO:     127.0.0.1:57504 - "GET /tasks HTTP/1.1" 200 OK
$ kill $SERVER; sleep 2
```

### 11. 테이블과 SQL, commit과 rollback

`Task` 클래스로 만들어진 실제 테이블입니다. `AUTOINCREMENT`라서 지운 번호를 다시 쓰지 않고, 외래 키는 없습니다.

```text
$ python -c "import sqlite3; print(sqlite3.connect('database.db').execute(\"select sql from sqlite_master where name='tasks'\").fetchone()[0])"
CREATE TABLE tasks (
	id INTEGER NOT NULL PRIMARY KEY AUTOINCREMENT,
	title VARCHAR(100) NOT NULL,
	content TEXT NOT NULL,
	due_date DATE,
	done BOOLEAN NOT NULL,
	created_at DATETIME NOT NULL
)
```

SQLAlchemy의 SQL 로그를 켜고 서비스 함수를 불렀습니다. 따로 만든 `trace.db`를 써서 `database.db`는 건드리지 않습니다.

<details>
<summary>실행한 코드 보기</summary>

```text
$ DATABASE_URL=sqlite:///trace.db python - <<'EOF' 2>&1 | grep -E '^(BEGIN|INSERT|SELECT|UPDATE|DELETE|COMMIT|ROLLBACK|---)' | cut -c1-100
> import logging
> from database import Base, SessionLocal, engine
> from models import Task
> from services.task_service import InvalidForm, TaskService
> Base.metadata.create_all(engine)
> logging.basicConfig(format="%(message)s")
> logging.getLogger("sqlalchemy.engine").setLevel(logging.INFO)
> step = logging.warning
> step("--- 1. 등록")
> with SessionLocal() as db:
>     TaskService(db).create_task({"title": "장보기"})
>
> step("--- 2. 빈 제목으로 등록")
> with SessionLocal() as db:
>     try:
>         TaskService(db).create_task({"title": " "})
>     except InvalidForm as error:
>         step("--- InvalidForm %s", error.errors)
>
> step("--- 3. 수정")
> with SessionLocal() as db:
>     TaskService(db).update_task(1, {"title": "장보기 완료", "done": True})
>
> step("--- 4. commit 없이 세션 닫기")
> with SessionLocal() as db:
>     db.get(Task, 1).title = "commit 하지 않은 제목"
>     db.flush()
>
> step("--- 5. 다시 읽기")
> with SessionLocal() as db:
>     step("--- title = %s", TaskService(db).get_task(1).title)
>
> step("--- 6. 삭제")
> with SessionLocal() as db:
>     TaskService(db).delete_task(1)
>
> EOF
```

</details>

```text
--- 1. 등록
BEGIN (implicit)
INSERT INTO tasks (title, content, due_date, done, created_at) VALUES (?, ?, ?, ?, ?)
COMMIT
BEGIN (implicit)
SELECT tasks.id, tasks.title, tasks.content, tasks.due_date, tasks.done, tasks.created_at
ROLLBACK
--- 2. 빈 제목으로 등록
--- InvalidForm {'title': '제목을 입력해 주세요.'}
--- 3. 수정
BEGIN (implicit)
SELECT tasks.id, tasks.title, tasks.content, tasks.due_date, tasks.done, tasks.created_at
UPDATE tasks SET title=?, done=? WHERE tasks.id = ?
COMMIT
--- 4. commit 없이 세션 닫기
BEGIN (implicit)
SELECT tasks.id, tasks.title, tasks.content, tasks.due_date, tasks.done, tasks.created_at
UPDATE tasks SET title=? WHERE tasks.id = ?
ROLLBACK
--- 5. 다시 읽기
BEGIN (implicit)
SELECT tasks.id, tasks.title, tasks.content, tasks.due_date, tasks.done, tasks.created_at
--- title = 장보기 완료
ROLLBACK
--- 6. 삭제
BEGIN (implicit)
SELECT tasks.id, tasks.title, tasks.content, tasks.due_date, tasks.done, tasks.created_at
DELETE FROM tasks WHERE tasks.id = ?
COMMIT
```

| 출력의 구간 | 읽는 법 |
| --- | --- |
| 1. 등록 | `COMMIT`으로 저장이 확정됩니다. 뒤의 `SELECT`(`refresh`)는 읽기라서 `ROLLBACK`으로 닫힙니다. |
| 2. 빈 제목으로 등록 | 검증에서 멈춰 SQL이 한 줄도 나가지 않습니다. |
| 3. 수정 | 바뀐 `title`, `done`만 `UPDATE`합니다. |
| 4. commit 없이 닫기 | `flush`로 `UPDATE`를 보냈지만 닫을 때 `ROLLBACK`됩니다. |
| 5. 다시 읽기 | 4번의 제목이 아니라 3번에서 저장한 제목이 나옵니다. |
| 6. 삭제 | `DELETE` 다음에 `COMMIT`합니다. |

### 12. 구조와 의존성 확인

역할별 폴더와 템플릿 파일입니다.

```text
$ find *.py routers services repositories models templates -name '*.py' -o -name '*.html' | sort
check_db.py
database.py
main.py
models/__init__.py
models/task.py
repositories/__init__.py
repositories/task_repository.py
routers/__init__.py
routers/home_router.py
routers/task_router.py
schemas.py
services/__init__.py
services/task_service.py
templates/base.html
templates/home.html
templates/not_found.html
templates/tasks/delete.html
templates/tasks/detail.html
templates/tasks/form.html
templates/tasks/list.html
templating.py
```

DB를 읽고 쓰는 `db.`와 `select(`는 저장소 파일에만 있습니다. 두 번째 검색은 아무것도 찾지 못했으므로(`exit=1`), 서비스와 저장소는 FastAPI의 요청이나 화면을 모릅니다.

```text
$ grep -rnE '\bdb\.|select\(' --include=*.py routers services repositories
repositories/task_repository.py:14:        query = select(Task).order_by(Task.id.desc())
repositories/task_repository.py:18:        return list(self.db.scalars(query))
repositories/task_repository.py:21:        return self.db.get(Task, task_id)
repositories/task_repository.py:25:        self.db.add(task)
repositories/task_repository.py:26:        self.db.commit()
repositories/task_repository.py:27:        self.db.refresh(task)
repositories/task_repository.py:32:        self.db.commit()
repositories/task_repository.py:35:        self.db.delete(task)
repositories/task_repository.py:36:        self.db.commit()
$ grep -rnwE 'fastapi|starlette|Request|Form|RedirectResponse|TemplateResponse' --include=*.py services repositories; echo "exit=$?"
exit=1
```

화면 6개는 모두 `TemplateResponse`로 그리고, 저장에 성공한 세 곳은 모두 303 리다이렉트입니다.

```text
$ grep -noE 'TemplateResponse\(request, "[^"]+"' main.py routers/*.py
main.py:30:TemplateResponse(request, "not_found.html"
routers/home_router.py:12:TemplateResponse(request, "home.html"
routers/task_router.py:44:TemplateResponse(request, "tasks/form.html"
routers/task_router.py:52:TemplateResponse(request, "tasks/list.html"
routers/task_router.py:79:TemplateResponse(request, "tasks/detail.html"
routers/task_router.py:105:TemplateResponse(request, "tasks/delete.html"
$ grep -nE 'redirect\(|RedirectResponse\(' routers/task_router.py
36:def redirect(url: str) -> RedirectResponse:
37:    return RedirectResponse(url, status_code=303)
71:    return redirect(f"/tasks/{task.id}?notice=created")
98:    return redirect(f"/tasks/{task_id}?notice=updated")
111:    return redirect("/tasks?notice=deleted")
```

관계와 로그인 코드는 없습니다. 아래 줄은 코드가 불러오는 이름 전부이며, 외부 패키지는 `fastapi`, `sqlalchemy`, `pydantic`, `starlette`이고 나머지는 표준 라이브러리와 이 프로젝트의 모듈입니다.

```text
$ grep -rnE 'relationship\(|ForeignKey|password|login' --include=*.py *.py models repositories services routers; echo "exit=$?"
exit=1
$ grep -rhE '^(from|import) ' --include=*.py *.py models repositories services routers tests | awk '{print $2}' | cut -d. -f1 | sort -u | paste -sd' '
collections contextlib database datetime fastapi models os pathlib pydantic re repositories routers schemas services socket sqlalchemy sqlite3 starlette subprocess sys tempfile templating time unittest urllib
```

### 13. 자동 시험

시험은 임시 DB로 실제 서버를 띄우고 HTTP 요청을 보냅니다.

| 시험 | 확인하는 것 |
| --- | --- |
| `test_main_pages` | 홈의 링크, 등록 폼, 빈 목록, CSS |
| `test_create_detail_edit_delete` | 등록, 상세, 수정, 삭제 확인, 삭제와 303 |
| `test_not_found` | 없는 번호와 주소의 404 |
| `test_validation_keeps_input_and_does_not_save` | 400, 입력값 유지, 저장하지 않음 |
| `test_search_treats_wildcards_literally` | `%`와 `_`를 글자로 검색 |
| `test_html_is_escaped` | `<script>`가 글자로 표시됨 |
| `test_data_survives_restart` | 서버를 다시 켜도 데이터 유지 |

```text
$ python -m unittest -v
test_create_detail_edit_delete (tests.test_app.AppTest.test_create_detail_edit_delete) ... ok
test_data_survives_restart (tests.test_app.AppTest.test_data_survives_restart) ... ok
test_html_is_escaped (tests.test_app.AppTest.test_html_is_escaped) ... ok
test_main_pages (tests.test_app.AppTest.test_main_pages) ... ok
test_not_found (tests.test_app.AppTest.test_not_found) ... ok
test_search_treats_wildcards_literally (tests.test_app.AppTest.test_search_treats_wildcards_literally) ... ok
test_validation_keeps_input_and_does_not_save (tests.test_app.AppTest.test_validation_keeps_input_and_does_not_save) ... ok

----------------------------------------------------------------------
Ran 7 tests in 14.249s

OK
$ for v in 3.10 3.11 3.12; do python$v -m venv .venv$v && .venv$v/bin/python -m pip install -q -r requirements.txt && .venv$v/bin/python --version && .venv$v/bin/python -m unittest 2>&1 | tail -n 3; done
Python 3.10.20
Ran 7 tests in 13.558s

OK
Python 3.11.18
Ran 7 tests in 13.350s

OK
Python 3.12.3
Ran 7 tests in 15.438s

OK
```

### 14. 8000번 포트의 요청과 서버 로그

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

## DB 확인 결과

위 요청을 마친 뒤 `python check_db.py`의 출력입니다. 수정한 값이 남아 있고 삭제한 2번은 없습니다.

```text
id | title | content | due_date | done | created_at
1 | '미션 보고서 제출' | '' | '2026-12-31' | 1 | '2026-12-23 06:55:37.818470'
총 1건
```

서버를 다시 켜도 데이터가 남는지는 `tests/test_app.py`의 `test_data_survives_restart`가 확인합니다.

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

역할을 나눈 이유는 바뀌는 이유가 서로 다르기 때문입니다. DB를 다루는 방법이 바뀌면 저장소를, 규칙이 바뀌면 서비스를, 화면 흐름이 바뀌면 라우터를 고칩니다. 라우터 한 함수에 모두 적으면 파일 수는 줄지만, 등록과 수정이 같은 검증을 각각 적게 되고 검증만 따로 시험하기 어렵습니다. 지금처럼 모델이 하나뿐인 크기에서는 `TaskService`의 조회 함수처럼 거의 전달만 하는 코드가 생기는 것이 단점입니다.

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

위 표의 SQL이 실제로 나가는 모습은 [11번 기록](#11-테이블과-sql-commit과-rollback)에 있습니다.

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

PRG는 브라우저의 폼 새로고침 문제를 푸는 방법이라 API에서는 필요 없습니다. 대신 프런트엔드가 저장 버튼의 중복 클릭, 로딩과 오류 표시를 맡습니다. 모바일 앱처럼 화면이 여러 종류일 때 유리하고, 지금처럼 화면이 하나면 SSR이 코드가 적습니다. 두 방식을 함께 두려면 같은 서비스를 쓰는 `routers/api_router.py`를 더하고, `main.py`에 등록한 뒤 API 주소의 404를 JSON으로 답하게 고칩니다.

### PostgreSQL로 바꾼다면

어디가 걸리는지 PostgreSQL 16.16과 `psycopg` 3.3.11로 확인했습니다(2026-12-24). 원래 코드는 그대로 두고 복사본에서만 시험했습니다. 먼저 접속 주소만 바꾸면 연결에서 실패합니다.

```text
$ export DATABASE_URL='postgresql+psycopg://postgres@/postgres?host=/tmp/pg-6-2&port=8162'
$ python -c "import database; database.engine.connect()" 2>&1 | grep -E 'Error:'
psycopg.ProgrammingError: invalid connection option "check_same_thread"
sqlalchemy.exc.ProgrammingError: (psycopg.ProgrammingError) invalid connection option "check_same_thread"
```

복사본의 `database.py`에서 SQLite 전용 설정만 빼면 등록, 수정, 삭제가 동작합니다. 검색은 `FILE`로 `file_name`을 찾지 못하고, `check_db.py`는 SQLite 파일만 읽습니다.

```text
$ sed -i 's/, connect_args={"check_same_thread": False}//' database.py
$ grep -n 'create_engine(' database.py
16:engine = create_engine(DATABASE_URL)
$ python -m uvicorn main:app --port 8162 > server.log 2>&1 &
[1] 7658
$ SERVER=$!; sleep 4
$ curl -s -i --data-urlencode 'title=file_name 정리' http://localhost:8162/tasks | grep -iE '^(HTTP|location)'
HTTP/1.1 303 See Other
location: /tasks/1?notice=created
$ curl -s -G -d q=file http://localhost:8162/tasks | grep -o '<a href="/tasks/[0-9]*">[^<]*</a>'
<a href="/tasks/1">file_name 정리</a>
$ curl -s -G -d q=FILE http://localhost:8162/tasks | grep '<p>'
<p>"FILE"이(가) 제목에 들어간 할 일이 없습니다.</p>
$ curl -s -i -d title=edited -d done=on http://localhost:8162/tasks/1/edit | grep -iE '^(HTTP|location)'
HTTP/1.1 303 See Other
location: /tasks/1?notice=updated
$ curl -s -i -X POST http://localhost:8162/tasks/1/delete | grep -iE '^(HTTP|location)'
HTTP/1.1 303 See Other
location: /tasks?notice=deleted
$ python check_db.py
database.db가 없습니다. 서버를 한 번 실행해 주세요.
$ kill $SERVER; sleep 2
```

| 고칠 곳 | 할 일 |
| --- | --- |
| `database.py` | `check_same_thread`를 빼거나 SQLite일 때만 넘김 |
| `requirements.txt` | 접속 패키지(`psycopg`) 추가. 이번 과제의 허용 목록 밖입니다 |
| `repositories/task_repository.py` | `contains`를 `icontains`로 바꿔 대소문자 구분 없이 검색 |
| `check_db.py` | `sqlite3` 대신 PostgreSQL에 접속하도록 다시 작성 |
| `tests/test_app.py` | SQLite 임시 파일을 지정하는 부분을 시험용 DB 주소로 변경 |
| 기존 데이터 | `database.db`의 내용은 자동으로 옮겨지지 않으므로 따로 이전 |

## 규모가 커질 때의 병목과 개선

| 병목 | 지금 코드 | 개선 |
| --- | --- | --- |
| 목록 | `find_all`이 모든 행을 읽어 한 화면에 그림 | `limit`, `offset`으로 페이지 나누기. 뒤 페이지까지 빨라야 하면 `id < 마지막 id` 방식 |
| 검색 | `LIKE '%검색어%'`는 앞이 `%`라 일반 인덱스를 쓰지 못하고 전체를 읽음 | SQLite FTS5나 검색 전용 엔진. 제목에 인덱스만 추가해서는 해결되지 않음 |
| 동시 쓰기 | SQLite는 한 번에 하나의 쓰기만 허용해, 쓰기가 몰리면 `database is locked`가 날 수 있음 | WAL 모드로 읽기와 쓰기의 충돌을 줄이고, 그래도 부족하면 PostgreSQL |
| 여러 서버 | DB가 한 컴퓨터의 파일 | 네트워크 DB로 옮김. 저장소 코드는 대부분 그대로이고 접속 주소와 `check_same_thread` 설정이 바뀜 |
| 구조 변경 | `create_all`은 기존 테이블을 바꾸지 않음 | Alembic으로 마이그레이션 |

## 한계

- 로그인과 권한이 없어 접속한 누구나 모든 할 일을 바꿀 수 있습니다. CSRF 방어도 없으므로 서버를 켠 컴퓨터 안에서만 쓰는 용도입니다.
- 두 사람이 같은 항목을 동시에 수정하면 나중에 저장한 값이 앞의 것을 덮어씁니다. 버전 칼럼을 두면 감지할 수 있습니다.
- 페이지 나누기가 없습니다.
- SQLite의 `LIKE`는 영문만 대소문자를 구분하지 않습니다.
- 모델 구조를 바꾸면 `database.db`를 지우고 다시 만들어야 합니다(데이터도 지워집니다).
- `created_at`은 시간대 정보가 없는 서버의 현지 시각입니다.
