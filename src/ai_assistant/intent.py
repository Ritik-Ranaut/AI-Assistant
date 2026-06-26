from __future__ import annotations

import re
from urllib.parse import urlparse

from .models import Intent, IntentType


APP_ALIASES = {
    "chrome": "chrome",
    "google chrome": "chrome",
    "edge": "msedge",
    "microsoft edge": "msedge",
    "vscode": "code",
    "vs code": "code",
    "visual studio code": "code",
    "notepad": "notepad",
    "calculator": "calc",
    "calc": "calc",
    "file explorer": "explorer",
    "explorer": "explorer",
}

WEBSITE_ALIASES = {
    "youtube": "https://www.youtube.com",
    "gmail": "https://mail.google.com",
    "google": "https://www.google.com",
    "github": "https://github.com",
    "chatgpt": "https://chatgpt.com",
}


class IntentDetector:
    """Small deterministic NLU layer for local commands."""

    def detect(self, text: str) -> Intent:
        raw = text.strip()
        normalized = self._strip_wake_words(self._normalize(raw))
        if not normalized:
            return Intent(IntentType.HELP, "help", raw=raw)

        if normalized in {"help", "what can you do", "commands"}:
            return Intent(IntentType.HELP, "help", raw=raw)

        remembered = self._match_remember(normalized)
        if remembered:
            key, value = remembered
            return Intent(IntentType.REMEMBER, "remember", key, {"value": value}, raw)

        recall_key = self._match_recall(normalized)
        if recall_key:
            return Intent(IntentType.RECALL, "recall", recall_key, raw=raw)

        if normalized.startswith(("open ", "launch ", "start ")):
            target = re.sub(r"^(open|launch|start)\s+", "", normalized).strip()
            return self._open_intent(target, raw)

        if normalized.startswith(("close ", "quit ", "exit ")):
            target = re.sub(r"^(close|quit|exit)\s+", "", normalized).strip()
            return Intent(IntentType.CLOSE_APP, "close", self._app_target(target), raw=raw)

        if normalized.startswith(("search ", "google ")):
            query = re.sub(r"^(search|google)\s+", "", normalized).strip()
            return Intent(IntentType.WEB_SEARCH, "search", query, raw=raw)

        if normalized.startswith(("research ", "find information about ", "find best ")):
            topic = re.sub(r"^(research|find information about|find best)\s+", "", normalized).strip()
            return Intent(IntentType.RESEARCH, "research", topic, raw=raw)

        folder = self._match_create_folder(normalized)
        if folder:
            return Intent(IntentType.CREATE_FOLDER, "create_folder", folder, raw=raw)

        if "screenshot" in normalized or "screen shot" in normalized:
            return Intent(IntentType.SCREENSHOT, "screenshot", raw=raw)

        if normalized.startswith(("type ", "write ")):
            content = re.sub(r"^(type|write)\s+", "", raw, flags=re.IGNORECASE).strip()
            return Intent(IntentType.TYPE_TEXT, "type", content, raw=raw)

        system_action = self._match_system(normalized)
        if system_action:
            return Intent(IntentType.SYSTEM, system_action, raw=raw)

        if normalized.endswith("?") or normalized.startswith(("what ", "who ", "when ", "where ", "why ", "how ", "tell me ")):
            return Intent(IntentType.QUESTION, "answer", raw, raw=raw)

        return Intent(IntentType.UNKNOWN, "unknown", raw, raw=raw)

    def _open_intent(self, target: str, raw: str) -> Intent:
        if target in WEBSITE_ALIASES or self._looks_like_url(target):
            return Intent(IntentType.OPEN_WEBSITE, "open", self._website_target(target), raw=raw)
        if target.startswith(("youtube and play ", "youtube play ")):
            query = re.sub(r"^youtube( and)? play\s+", "", target).strip()
            return Intent(IntentType.WEB_SEARCH, "search", f"site:youtube.com {query}", raw=raw)
        return Intent(IntentType.OPEN_APP, "open", self._app_target(target), raw=raw)

    def _match_remember(self, normalized: str) -> tuple[str, str] | None:
        match = re.match(r"remember (?:that )?my (.+?) is (.+)", normalized)
        if match:
            return match.group(1).strip(), match.group(2).strip()
        match = re.match(r"remember (.+?) as (.+)", normalized)
        if match:
            return match.group(1).strip(), match.group(2).strip()
        return None

    def _match_recall(self, normalized: str) -> str | None:
        match = re.match(r"what is my (.+)", normalized)
        if match:
            return match.group(1).strip().rstrip("?")
        match = re.match(r"do you remember my (.+)", normalized)
        if match:
            return match.group(1).strip().rstrip("?")
        return None

    def _match_create_folder(self, normalized: str) -> str | None:
        patterns = [
            r"create (?:a )?folder (?:named|called) (.+)",
            r"make (?:a )?folder (?:named|called) (.+)",
        ]
        for pattern in patterns:
            match = re.match(pattern, normalized)
            if match:
                return match.group(1).strip()
        return None

    def _match_system(self, normalized: str) -> str | None:
        system_commands = {
            "shutdown laptop": "shutdown",
            "shut down laptop": "shutdown",
            "shutdown computer": "shutdown",
            "restart laptop": "restart",
            "restart computer": "restart",
            "lock screen": "lock",
            "lock laptop": "lock",
            "sleep laptop": "sleep",
            "sleep computer": "sleep",
            "mute volume": "mute",
            "volume up": "volume_up",
            "volume down": "volume_down",
            "battery": "battery",
            "battery status": "battery",
            "what is battery status": "battery",
            "system info": "system_info",
            "system information": "system_info",
            "what is system information": "system_info",
        }
        return system_commands.get(normalized)

    def _app_target(self, target: str) -> str:
        return APP_ALIASES.get(target, target)

    def _website_target(self, target: str) -> str:
        if target in WEBSITE_ALIASES:
            return WEBSITE_ALIASES[target]
        if not target.startswith(("http://", "https://")):
            return f"https://{target}"
        return target

    def _looks_like_url(self, target: str) -> bool:
        if "." in target and " " not in target:
            parsed = urlparse(target if "://" in target else f"https://{target}")
            return bool(parsed.netloc)
        return False

    def _normalize(self, text: str) -> str:
        text = text.strip().lower()
        text = re.sub(r"\s+", " ", text)
        return text

    def _strip_wake_words(self, text: str) -> str:
        wake_prefixes = (
            "hey assistant",
            "hello assistant",
            "hi assistant",
            "hey ai",
            "hello ai",
            "hey jarvis",
            "hello jarvis",
            "hey",
        )
        for prefix in wake_prefixes:
            if text == prefix:
                return ""
            if text.startswith(f"{prefix} "):
                return text[len(prefix) :].strip(" ,.")
        return text
