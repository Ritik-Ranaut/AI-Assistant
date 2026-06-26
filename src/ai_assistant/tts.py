from __future__ import annotations


class Speaker:
    def __init__(self, enabled: bool = True):
        self.enabled = enabled
        self._engine = None

    def speak(self, text: str) -> None:
        if not self.enabled:
            return
        try:
            engine = self._get_engine()
            engine.say(text)
            engine.runAndWait()
        except Exception:
            return

    def _get_engine(self):
        if self._engine is None:
            import pyttsx3

            self._engine = pyttsx3.init()
        return self._engine

