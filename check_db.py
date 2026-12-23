# database.db에 저장된 내용을 앱(ORM)을 거치지 않고 직접 읽어 보여 줍니다.
import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent / "database.db"


def main() -> None:
    if not DB_PATH.exists():
        print("database.db가 없습니다. 서버를 한 번 실행해 주세요.")
        return
    connection = sqlite3.connect(DB_PATH)
    try:
        cursor = connection.execute(
            "SELECT id, title, content, due_date, done, created_at FROM tasks ORDER BY id"
        )
        print(" | ".join(column[0] for column in cursor.description))
        rows = cursor.fetchall()
        for row in rows:
            # repr을 쓰면 줄바꿈과 빈 값(None)이 그대로 보입니다.
            print(" | ".join(repr(value) for value in row))
        print(f"총 {len(rows)}건")
    finally:
        connection.close()


if __name__ == "__main__":
    main()
