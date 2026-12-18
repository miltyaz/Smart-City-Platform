import json
import sys
import threading
import webbrowser
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from pathlib import Path
from urllib.parse import urlparse, parse_qs

from city.system import CitySystem
from city.api import get_state, handle_post

PORT = 8000
WEB = Path(__file__).resolve().parent / "web"
TYPES = {".html": "text/html", ".css": "text/css", ".js": "application/javascript"}

system = CitySystem()
lock = threading.Lock()


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):  
        pass

    def send(self, data, code=200, ctype="application/json"):
        body = data if isinstance(data, bytes) else json.dumps(data, ensure_ascii=False).encode()
        self.send_response(code)
        self.send_header("Content-Type", ctype + "; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        url = urlparse(self.path)
        if url.path == "/api/state":
            user = parse_qs(url.query).get("user", ["admin"])[0]
            with lock:
                code, data = get_state(system, user)
            return self.send(data, code)
        name = "index.html" if url.path == "/" else url.path.lstrip("/")
        file = (WEB / name).resolve()
        if WEB not in file.parents or not file.is_file():
            return self.send({"error": "not found"}, 404)
        self.send(file.read_bytes(), ctype=TYPES.get(file.suffix, "text/plain"))

    def do_POST(self):
        try:
            length = int(self.headers.get("Content-Length", 0))
            data = json.loads(self.rfile.read(min(length, 10_000)) or "{}")
        except ValueError:
            return self.send({"error": "Некорректный запрос"}, 400)
        with lock:
            code, answer = handle_post(system, self.path, data)
        self.send(answer, code)


def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except AttributeError:
        pass
    server = ThreadingHTTPServer(("127.0.0.1", PORT), Handler)
    url = f"http://127.0.0.1:{PORT}"
    print(f"Сайт запущен: {url}\nОстановить: Ctrl+C")
    threading.Timer(1, webbrowser.open, [url]).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nСервер остановлен")


if __name__ == "__main__":
    main()
