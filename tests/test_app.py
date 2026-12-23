# 실제 uvicorn 서버를 띄우고 표준 라이브러리로 요청을 보내는 시험
import os
import re
import socket
import subprocess
import sys
import tempfile
import time
import unittest
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


# 리다이렉트를 따라가지 않아야 303 응답 자체를 확인할 수 있습니다.
class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


# 시스템 프록시 설정을 무시하고 로컬 서버에 직접 접속합니다.
OPENER = urllib.request.build_opener(urllib.request.ProxyHandler({}), NoRedirect)


def free_port() -> int:
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


class AppTest(unittest.TestCase):
    # 임시 DB를 쓰므로 내 database.db는 건드리지 않습니다.
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.addCleanup(self.folder.cleanup)
        self.start_server()
        self.addCleanup(self.stop_server)

    def start_server(self):
        port = free_port()
        self.base = f"http://127.0.0.1:{port}"
        url = f"sqlite:///{Path(self.folder.name) / 'test.db'}"
        self.server = subprocess.Popen(
            [sys.executable, "-m", "uvicorn", "main:app", "--port", str(port), "--log-level", "warning"],
            cwd=ROOT,
            env={**os.environ, "DATABASE_URL": url},
        )
        for _ in range(100):
            try:
                self.request("/")
                return
            except urllib.error.URLError:
                time.sleep(0.1)
        self.stop_server()
        self.fail("서버가 시작되지 않았습니다.")

    def stop_server(self):
        self.server.terminate()
        self.server.wait(timeout=10)

    # (상태 코드, 본문, Location 헤더)를 돌려줍니다. data를 주면 POST입니다.
    def request(self, path, data=None):
        body = urllib.parse.urlencode(data).encode() if data is not None else None
        try:
            with OPENER.open(self.base + path, data=body, timeout=10) as response:
                return response.status, response.read().decode(), response.headers.get("Location")
        except urllib.error.HTTPError as error:
            with error:
                return error.code, error.read().decode(), error.headers.get("Location")

    # 할 일을 만들고 상세 화면 경로를 돌려줍니다.
    def create(self, title, **fields):
        status, _, location = self.request("/tasks", {"title": title, **fields})
        self.assertEqual(status, 303)
        self.assertRegex(location, r"^/tasks/\d+\?notice=created$")
        return location.split("?")[0]

    def test_main_pages(self):
        status, body, _ = self.request("/")
        self.assertEqual(status, 200)
        self.assertIn('href="/tasks"', body)
        self.assertIn('href="/tasks/new"', body)
        self.assertEqual(self.request("/tasks/new")[0], 200)
        self.assertIn("아직 등록한 할 일이 없습니다", self.request("/tasks")[1])
        self.assertEqual(self.request("/static/style.css")[0], 200)

    def test_create_detail_edit_delete(self):
        path = self.create("보고서 쓰기", content="1장\r\n2장", due_date="2026-12-31")
        body = self.request(path)[1]
        for text in ("보고서 쓰기", "1장\n2장", "2026-12-31", "미완료", "작성일시"):
            self.assertIn(text, body)
        self.assertIn("보고서 쓰기", self.request("/tasks")[1])
        self.assertIn('value="보고서 쓰기"', self.request(path + "/edit")[1])

        # 수정: 마감일을 비우고 완료로 바꿉니다.
        status, _, location = self.request(
            path + "/edit", {"title": "보고서 제출", "content": "", "due_date": "", "done": "on"}
        )
        self.assertEqual((status, location), (303, path + "?notice=updated"))
        body = self.request(location)[1]
        self.assertIn("수정한 내용을 저장했습니다", body)
        self.assertIn("보고서 제출", body)
        self.assertNotIn("미완료", body)
        self.assertNotIn("2026-12-31", body)

        # 확인 화면(GET)만으로는 지워지지 않습니다.
        self.assertEqual(self.request(path + "/delete")[0], 200)
        self.assertEqual(self.request(path)[0], 200)
        status, _, location = self.request(path + "/delete", {})
        self.assertEqual((status, location), (303, "/tasks?notice=deleted"))
        self.assertEqual(self.request(path)[0], 404)

    def test_not_found(self):
        for path in ("/tasks/999", "/tasks/999/edit", "/tasks/999/delete", "/tasks/0",
                     "/tasks/abc", "/tasks/99999999999999999999", "/nothing"):
            with self.subTest(path=path):
                status, body, _ = self.request(path)
                self.assertEqual(status, 404)
                self.assertIn("해당 데이터를 찾을 수 없습니다", body)
        self.assertEqual(self.request("/tasks/999/edit", {"title": "x"})[0], 404)
        self.assertEqual(self.request("/tasks/999/delete", {})[0], 404)

    def test_validation_keeps_input_and_does_not_save(self):
        cases = [
            ({"title": "   ", "content": "남아야 하는 내용"}, "제목을 입력해 주세요", "남아야 하는 내용"),
            ({"title": "가" * 101}, "제목은 100자까지", "가" * 101),
            ({"title": "t", "content": "a" * 2001}, "내용은 2000자까지", "a" * 2001),
            ({"title": "t", "due_date": "2026-02-30"}, "실제 날짜", 'value="2026-02-30"'),
        ]
        for data, message, kept in cases:
            with self.subTest(message=message):
                status, body, _ = self.request("/tasks", data)
                self.assertEqual(status, 400)
                self.assertIn(message, body)
                self.assertIn(kept, body)
        self.assertIn("아직 등록한 할 일이 없습니다", self.request("/tasks")[1])

        path = self.create("원래 제목")
        self.assertEqual(self.request(path + "/edit", {"title": ""})[0], 400)
        self.assertIn("원래 제목", self.request(path)[1])

    def test_search_treats_wildcards_literally(self):
        for title in ("할인 50% 확인", "file_name 정리", "그냥 메모"):
            self.create(title)

        def titles(keyword):
            body = self.request("/tasks?q=" + urllib.parse.quote(keyword))[1]
            return set(re.findall(r'<a href="/tasks/\d+">(.*?)</a>', body))

        self.assertEqual(titles("%"), {"할인 50% 확인"})
        self.assertEqual(titles("_"), {"file_name 정리"})
        self.assertEqual(titles("메모"), {"그냥 메모"})
        self.assertEqual(titles("FILE"), {"file_name 정리"})
        self.assertEqual(titles("없는말"), set())
        self.assertEqual(len(titles("")), 3)

    def test_html_is_escaped(self):
        path = self.create("<script>alert(1)</script>")
        body = self.request(path)[1]
        self.assertNotIn("<script>", body)
        self.assertIn("&lt;script&gt;", body)

    def test_data_survives_restart(self):
        path = self.create("재시작 후에도 남는 일")
        self.stop_server()
        self.start_server()
        self.assertIn("재시작 후에도 남는 일", self.request(path)[1])


if __name__ == "__main__":
    unittest.main()
