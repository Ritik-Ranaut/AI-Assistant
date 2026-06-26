from __future__ import annotations

import json
import mimetypes
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

from .app import AssistantApp


ROOT = Path(__file__).resolve().parents[2]
FRONTEND_DIR = ROOT / "frontend"


class AssistantWebServer:
    def __init__(self) -> None:
        self.app = AssistantApp()

    def command(self, text: str) -> dict[str, object]:
        response = self.app.handle(text)
        return {
            "text": response.text,
            "requiresConfirmation": response.requires_confirmation,
            "executed": response.executed,
            "intent": {
                "type": response.intent.type.value,
                "action": response.intent.action,
                "target": response.intent.target,
            },
            "memory": self.memory(),
            "status": self.status(),
        }

    def memory(self) -> list[dict[str, str]]:
        return [{"key": key, "value": value} for key, value in self.app.memory.recent()]

    def status(self) -> dict[str, str]:
        provider = self.app.ai.provider()
        if provider == "openai":
            ai_mode = "Online AI"
        elif provider == "gemini":
            ai_mode = "Gemini AI"
        else:
            ai_mode = "Offline AI"
        return {"aiMode": ai_mode, "safety": "On"}


STATE = AssistantWebServer()


class RequestHandler(BaseHTTPRequestHandler):
    def do_GET(self) -> None:
        parsed = urlparse(self.path)
        if parsed.path == "/api/status":
            self._json({"status": STATE.status(), "memory": STATE.memory()})
            return
        self._serve_static(parsed.path)

    def do_POST(self) -> None:
        parsed = urlparse(self.path)
        if parsed.path != "/api/command":
            self.send_error(404)
            return

        try:
            length = int(self.headers.get("Content-Length", "0"))
            payload = json.loads(self.rfile.read(length).decode("utf-8"))
            text = str(payload.get("text", "")).strip()
            if not text:
                self._json({"error": "Command text is required."}, status=400)
                return
            self._json(STATE.command(text))
        except Exception as exc:
            self._json({"error": str(exc)}, status=500)

    def log_message(self, format: str, *args: object) -> None:
        return

    def _serve_static(self, path: str) -> None:
        relative = "index.html" if path in {"", "/"} else path.lstrip("/")
        target = (FRONTEND_DIR / relative).resolve()
        if not str(target).startswith(str(FRONTEND_DIR.resolve())):
            self.send_error(403)
            return
        if not target.exists() or not target.is_file():
            target = FRONTEND_DIR / "index.html"

        content_type, _encoding = mimetypes.guess_type(target)
        self.send_response(200)
        self.send_header("Content-Type", content_type or "application/octet-stream")
        self.end_headers()
        self.wfile.write(target.read_bytes())

    def _json(self, payload: dict[str, object] | list[object], status: int = 200) -> None:
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


def main() -> None:
    host = "127.0.0.1"
    port = 8765
    server = ThreadingHTTPServer((host, port), RequestHandler)
    url = f"http://{host}:{port}"
    print(f"React frontend running at {url}")
    webbrowser.open(url)
    server.serve_forever()


if __name__ == "__main__":
    main()
