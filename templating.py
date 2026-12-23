# 모든 라우터가 함께 쓰는 Jinja2 설정
from fastapi.templating import Jinja2Templates

from database import BASE_DIR

templates = Jinja2Templates(directory=BASE_DIR / "templates")
