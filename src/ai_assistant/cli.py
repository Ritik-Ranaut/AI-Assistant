from __future__ import annotations

from .app import AssistantApp
from .speech import SpeechRecognizer
from .tts import Speaker


def main() -> None:
    app = AssistantApp()
    speaker = Speaker(enabled=True)
    speech = SpeechRecognizer()
    print("Voice Assistant ready. Type a command, ':voice' to listen, or ':quit' to exit.")

    while True:
        user_text = input("> ").strip()
        if user_text in {":quit", "quit", "exit"}:
            break
        if user_text == ":voice":
            try:
                user_text = speech.listen_once()
                print(f"You said: {user_text}")
            except Exception as exc:
                print(f"Voice input failed: {exc}")
                continue

        response = app.handle(user_text)
        print(response.text)
        speaker.speak(response.text)


if __name__ == "__main__":
    main()

