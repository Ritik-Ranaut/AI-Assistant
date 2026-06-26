from __future__ import annotations

import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parent
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from ai_assistant import AssistantApp


def main() -> None:
    app = AssistantApp()
    provider = app.ai.provider()
    print(f"Detected provider: {provider}")
    print(f"Gemini model: {app.settings.gemini_model}")
    print(f"Gemini fallbacks: {app.settings.gemini_fallback_models}")
    print(f"OpenAI model: {app.settings.openai_model}")
    if app.settings.gemini_api_key and not app.settings.gemini_api_key.startswith("AIza"):
        print("Warning: GEMINI_API_KEY does not look like a Google AI Studio key.")
        print("Create one at https://aistudio.google.com/app/apikey and replace GEMINI_API_KEY in .env.")
    print()
    print(app.handle("what is artificial intelligence?").text)


if __name__ == "__main__":
    main()
