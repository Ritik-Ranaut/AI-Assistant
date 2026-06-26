from __future__ import annotations

from .ai import AIClient
from .automation import AutomationController
from .browser import BrowserController
from .config import Settings, ensure_app_dirs
from .intent import IntentDetector
from .memory import MemoryStore
from .models import AssistantResponse, Intent, IntentType
from .research import ResearchAgent
from .safety import SafetyLayer


class AssistantApp:
    def __init__(self, settings: Settings | None = None):
        self.settings = settings or Settings()
        ensure_app_dirs(self.settings)
        self.intent_detector = IntentDetector()
        self.safety = SafetyLayer()
        self.memory = MemoryStore(self.settings.memory_path)
        self.ai = AIClient(self.settings)
        self.research_agent = ResearchAgent(self.ai)
        self.browser = BrowserController()
        self.automation = AutomationController(self.settings.screenshot_dir)
        self.pending_intent: Intent | None = None

    def handle(self, text: str) -> AssistantResponse:
        if self.pending_intent:
            return self._handle_confirmation(text)

        intent = self.intent_detector.detect(text)
        if self.safety.requires_confirmation(intent):
            self.pending_intent = intent
            return AssistantResponse(
                text=f"Please confirm: should I {intent.action.replace('_', ' ')} {intent.target}? Reply yes or no.",
                intent=intent,
                requires_confirmation=True,
            )
        return self._execute(intent)

    def _handle_confirmation(self, text: str) -> AssistantResponse:
        intent = self.pending_intent
        assert intent is not None
        if self.safety.is_confirmation(text):
            self.pending_intent = None
            return self._execute(intent)
        if self.safety.is_denial(text):
            self.pending_intent = None
            return AssistantResponse("Cancelled.", intent, executed=False)
        return AssistantResponse("Please reply yes or no.", intent, requires_confirmation=True)

    def _execute(self, intent: Intent) -> AssistantResponse:
        handlers = {
            IntentType.OPEN_APP: lambda: self.automation.open_app(intent.target),
            IntentType.CLOSE_APP: lambda: self.automation.close_app(intent.target),
            IntentType.OPEN_WEBSITE: lambda: self.browser.open_website(intent.target),
            IntentType.WEB_SEARCH: lambda: self.browser.search(intent.target),
            IntentType.RESEARCH: lambda: self.research_agent.research(intent.target),
            IntentType.QUESTION: lambda: self.ai.answer(intent.target),
            IntentType.REMEMBER: lambda: self._remember(intent),
            IntentType.RECALL: lambda: self._recall(intent.target),
            IntentType.CREATE_FOLDER: lambda: self.automation.create_folder(intent.target),
            IntentType.SCREENSHOT: lambda: self.automation.screenshot(),
            IntentType.TYPE_TEXT: lambda: self.automation.type_text(intent.target),
            IntentType.SYSTEM: lambda: self.automation.system(intent.action),
            IntentType.HELP: self._help,
            IntentType.UNKNOWN: lambda: "I did not understand that command.",
        }
        text = handlers[intent.type]()
        return AssistantResponse(text=text, intent=intent, executed=True)

    def _remember(self, intent: Intent) -> str:
        value = str(intent.args.get("value", "")).strip()
        if not intent.target or not value:
            return "Tell me what to remember, like: remember my favorite IDE is VS Code."
        self.memory.remember(intent.target, value)
        return f"I will remember your {intent.target}."

    def _recall(self, key: str) -> str:
        value = self.memory.recall(key)
        if value is None:
            return f"I do not have a memory for {key} yet."
        return f"Your {key} is {value}."

    def _help(self) -> str:
        return (
            "Try commands like open chrome, search latest AI news, research MERN interview questions, "
            "remember my favorite IDE is VS Code, take a screenshot, or shutdown laptop."
        )

