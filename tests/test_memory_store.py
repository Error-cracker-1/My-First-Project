import tempfile
import unittest
from pathlib import Path

from memory_store import MemoryStore, MemoryStoreError


class MemoryStoreTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.store = MemoryStore(Path(self.temp_dir.name) / "test.sqlite3")

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_memory_is_disabled_by_default(self):
        self.assertFalse(self.store.is_enabled("browser-a"))
        self.assertEqual(self.store.retrieve_relevant("browser-a", "Python"), [])

    def test_memories_are_isolated_by_owner(self):
        self.store.set_enabled("browser-a", True)
        self.store.set_enabled("browser-b", True)
        self.store.add_memory("browser-a", "I prefer Python examples")
        self.assertEqual(len(self.store.list_memories("browser-a")), 1)
        self.assertEqual(self.store.list_memories("browser-b"), [])

    def test_add_update_delete_memory(self):
        self.store.set_enabled("browser-a", True)
        item = self.store.add_memory("browser-a", "Use Python")
        self.assertEqual(item["content"], "Use Python")
        updated = self.store.update_memory("browser-a", item["id"], "Use Python 3")
        self.assertEqual(updated["content"], "Use Python 3")
        self.assertTrue(self.store.delete_memory("browser-a", item["id"]))
        self.assertFalse(self.store.delete_memory("browser-a", item["id"]))

    def test_retrieval_returns_relevant_memories_only_when_enabled(self):
        self.store.add_memory("browser-a", "I prefer Python code examples")
        self.assertEqual(self.store.retrieve_relevant("browser-a", "Python"), [])
        self.store.set_enabled("browser-a", True)
        self.store.add_memory("browser-a", "I use Windows for development")
        results = self.store.retrieve_relevant("browser-a", "Please show Python code")
        self.assertIn("I prefer Python code examples", results)
        self.assertNotIn("I use Windows for development", results)

    def test_disabling_memory_stops_retrieval_but_keeps_saved_items(self):
        self.store.set_enabled("browser-a", True)
        self.store.add_memory("browser-a", "I prefer Python")
        self.store.set_enabled("browser-a", False)
        self.assertEqual(self.store.retrieve_relevant("browser-a", "Python"), [])
        self.assertEqual(len(self.store.list_memories("browser-a")), 1)

    def test_clear_memories_preserves_settings(self):
        self.store.set_enabled("browser-a", True)
        self.store.add_memory("browser-a", "Remember Python")
        self.store.clear_memories("browser-a")
        self.assertTrue(self.store.is_enabled("browser-a"))
        self.assertEqual(self.store.list_memories("browser-a"), [])

    def test_rejects_invalid_content(self):
        with self.assertRaises(MemoryStoreError):
            self.store.add_memory("browser-a", " ")
        with self.assertRaises(MemoryStoreError):
            self.store.add_memory("browser-a", "x" * 2001)


if __name__ == "__main__":
    unittest.main()
