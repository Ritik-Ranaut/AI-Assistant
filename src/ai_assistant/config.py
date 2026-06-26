from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path


def load_dotenv(path: Path | None = None) -> None:
    env_path = path or Path.cwd() / ".env"
    if not env_path.exists():
        return
    for raw_line in env_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        name, value = line.split("=", 1)
        os.environ.setdefault(name.strip(), value.strip().strip('"').strip("'"))


load_dotenv()

APP_DIR = Path(os.environ.get("VOICE_ASSISTANT_HOME", Path.cwd() / ".voice_assistant"))


@dataclass(frozen=True)
class Settings:
    memory_path: Path = APP_DIR / "memory.sqlite3"
    screenshot_dir: Path = APP_DIR / "screenshots"
    openai_api_key: str | None = os.environ.get("OPENAI_API_KEY")
    openai_model: str = os.environ.get("OPENAI_MODEL", "gpt-4o-mini")
    gemini_api_key: str | None = os.environ.get("GEMINI_API_KEY")
    gemini_model: str = os.environ.get("GEMINI_MODEL", "gemini-3.5-flash")
    gemini_fallback_models: str = os.environ.get(
        "GEMINI_FALLBACK_MODELS",
        "gemini-flash-latest,gemini-2.5-flash,gemini-2.5-flash-lite",
    )
    risky_confirmation_timeout_seconds: int = 30


def ensure_app_dirs(settings: Settings) -> None:
    settings.memory_path.parent.mkdir(parents=True, exist_ok=True)
    settings.screenshot_dir.mkdir(parents=True, exist_ok=True)
