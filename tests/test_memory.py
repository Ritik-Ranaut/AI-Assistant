import tempfile
import unittest
from pathlib import Path

from ai_assistant.memory import MemoryStore


class MemoryStoreTest(unittest.TestCase):
    def test_memory_roundtrip(self):
        with tempfile.TemporaryDirectory() as directory:
            store = MemoryStore(Path(directory) / "memory.sqlite3")
            store.remember("favorite IDE", "VS Code")
            self.assertEqual(store.recall("favorite ide"), "VS Code")


if __name__ == "__main__":
    unittest.main()
