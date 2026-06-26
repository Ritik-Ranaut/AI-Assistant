from __future__ import annotations

from .models import Intent, IntentType


RISKY_INTENTS = {
    IntentType.CLOSE_APP,
    IntentType.SYSTEM,
}

RISKY_SYSTEM_ACTIONS = {"shutdown", "restart", "sleep", "lock"}


class SafetyLayer:
    def requires_confirmation(self, intent: Intent) -> bool:
        if intent.type not in RISKY_INTENTS:
            return False
        if intent.type == IntentType.SYSTEM:
            return intent.action in RISKY_SYSTEM_ACTIONS
        return True

    def is_confirmation(self, text: str) -> bool:
        return text.strip().lower() in {"yes", "y", "confirm", "do it", "proceed"}

    def is_denial(self, text: str) -> bool:
        return text.strip().lower() in {"no", "n", "cancel", "stop", "don't", "do not"}

