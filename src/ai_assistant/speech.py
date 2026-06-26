from __future__ import annotations


class SpeechRecognizer:
    def __init__(
        self,
        ambient_duration: float = 1.0,
        energy_threshold: int | None = None,
        pause_threshold: float = 0.8,
        phrase_threshold: float = 0.25,
        non_speaking_duration: float = 0.5,
    ) -> None:
        self.ambient_duration = ambient_duration
        self.energy_threshold = energy_threshold
        self.pause_threshold = pause_threshold
        self.phrase_threshold = phrase_threshold
        self.non_speaking_duration = non_speaking_duration

    def listen_once(self, timeout: int = 8, phrase_time_limit: int = 12) -> str:
        try:
            import speech_recognition as sr
        except ImportError:
            raise RuntimeError("SpeechRecognition is not installed.")

        recognizer = sr.Recognizer()
        recognizer.dynamic_energy_threshold = self.energy_threshold is None
        if self.energy_threshold is not None:
            recognizer.energy_threshold = self.energy_threshold
        recognizer.pause_threshold = self.pause_threshold
        recognizer.phrase_threshold = self.phrase_threshold
        recognizer.non_speaking_duration = self.non_speaking_duration

        with sr.Microphone() as source:
            recognizer.adjust_for_ambient_noise(source, duration=self.ambient_duration)
            audio = recognizer.listen(source, timeout=timeout, phrase_time_limit=phrase_time_limit)

        try:
            return recognizer.recognize_google(audio)
        except sr.UnknownValueError as exc:
            raise RuntimeError("I heard audio, but could not understand it. Try speaking closer to the microphone.") from exc
        except sr.RequestError as exc:
            raise RuntimeError(f"Speech recognition service failed: {exc}") from exc
