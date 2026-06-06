import os
import tempfile
import unittest
from backend.memory import LongTermMemory


class MemoryTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.db_path = os.path.join(self.temp_dir.name, 'memory.db')
        self.memory = LongTermMemory(db_path=self.db_path)

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_set_and_get_preference(self):
        self.assertTrue(self.memory.set_preference('theme', 'dark'))
        self.assertEqual(self.memory.get_preference('theme'), 'dark')

    def test_user_profile_lifecycle(self):
        self.assertTrue(self.memory.set_user_profile('Alice', age=30, elderly_mode=False))
        profile = self.memory.get_user_profile()
        self.assertIsNotNone(profile)
        self.assertEqual(profile['name'], 'Alice')
        self.assertEqual(profile['age'], 30)
        self.assertFalse(profile['elderly_mode'])

    def test_store_and_retrieve_conversation(self):
        self.memory.store_conversation('Hello', 'Hi there', emotion='happy')
        history = self.memory.get_conversation_history(limit=5, days=1)
        self.assertTrue(len(history) >= 1)
        self.assertEqual(history[0]['user_input'], 'Hello')
        self.assertEqual(history[0]['ai_response'], 'Hi there')

    def test_remember_and_forget_entities(self):
        self.assertTrue(self.memory.remember_entity('test entity', entity_type='thing'))
        entities = self.memory.get_entities()
        self.assertTrue(any(entity['value'] == 'test entity' for entity in entities))
        self.assertTrue(self.memory.forget_entity('test entity'))
        entities_after = self.memory.get_entities()
        self.assertFalse(any(entity['value'] == 'test entity' for entity in entities_after))


if __name__ == '__main__':
    unittest.main()
