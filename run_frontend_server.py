from __future__ import annotations

import sys
from http.server import ThreadingHTTPServer
from pathlib import Path


ROOT = Path(__file__).resolve().parent
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from ai_assistant.web_server import RequestHandler


if __name__ == "__main__":
    url = "http://127.0.0.1:8765"
    print(f"Assistant face running at {url}")
    print("Keep this terminal open. Press Ctrl+C only when you want to stop it.")
    try:
        ThreadingHTTPServer(("127.0.0.1", 8765), RequestHandler).serve_forever()
    except KeyboardInterrupt:
        print("\nAssistant stopped.")
