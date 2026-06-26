import unittest

from ai_assistant.intent import IntentDetector
from ai_assistant.models import IntentType


class IntentDetectorTest(unittest.TestCase):
    def test_open_app_alias(self):
        intent = IntentDetector().detect("Open VS Code")
        self.assertEqual(intent.type, IntentType.OPEN_APP)
        self.assertEqual(intent.target, "code")

    def test_wake_word_prefix_is_ignored(self):
        intent = IntentDetector().detect("Hey assistant open VS Code")
        self.assertEqual(intent.type, IntentType.OPEN_APP)
        self.assertEqual(intent.target, "code")

    def test_wake_word_alone_opens_help(self):
        intent = IntentDetector().detect("hey")
        self.assertEqual(intent.type, IntentType.HELP)

    def test_open_website_alias(self):
        intent = IntentDetector().detect("open youtube")
        self.assertEqual(intent.type, IntentType.OPEN_WEBSITE)
        self.assertEqual(intent.target, "https://www.youtube.com")

    def test_research(self):
        intent = IntentDetector().detect("research latest AI trends")
        self.assertEqual(intent.type, IntentType.RESEARCH)
        self.assertEqual(intent.target, "latest ai trends")

    def test_memory_command(self):
        intent = IntentDetector().detect("Remember my favorite IDE is VS Code")
        self.assertEqual(intent.type, IntentType.REMEMBER)
        self.assertEqual(intent.target, "favorite ide")
        self.assertEqual(intent.args["value"], "vs code")

    def test_risky_system_command(self):
        intent = IntentDetector().detect("shutdown laptop")
        self.assertEqual(intent.type, IntentType.SYSTEM)
        self.assertEqual(intent.action, "shutdown")

    def test_battery_status_command(self):
        intent = IntentDetector().detect("battery status")
        self.assertEqual(intent.type, IntentType.SYSTEM)
        self.assertEqual(intent.action, "battery")

    def test_system_info_command(self):
        intent = IntentDetector().detect("system info")
        self.assertEqual(intent.type, IntentType.SYSTEM)
        self.assertEqual(intent.action, "system_info")


if __name__ == "__main__":
    unittest.main()
