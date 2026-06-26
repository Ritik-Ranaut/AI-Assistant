from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any


class IntentType(str, Enum):
    OPEN_APP = "open_app"
    CLOSE_APP = "close_app"
    OPEN_WEBSITE = "open_website"
    WEB_SEARCH = "web_search"
    RESEARCH = "research"
    QUESTION = "question"
    REMEMBER = "remember"
    RECALL = "recall"
    CREATE_FOLDER = "create_folder"
    SCREENSHOT = "screenshot"
    TYPE_TEXT = "type_text"
    SYSTEM = "system"
    HELP = "help"
    UNKNOWN = "unknown"


@dataclass(frozen=True)
class Intent:
    type: IntentType
    action: str
    target: str = ""
    args: dict[str, Any] = field(default_factory=dict)
    raw: str = ""


@dataclass(frozen=True)
class AssistantResponse:
    text: str
    intent: Intent
    requires_confirmation: bool = False
    executed: bool = False

