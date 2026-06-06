import unittest
from unittest.mock import patch
from backend.ai_engine import VoiceAIEngine


class AIEngineTests(unittest.TestCase):
    def setUp(self):
        self.engine = VoiceAIEngine()
        self.engine.wake_word = 'hello mr fox'

    @patch.object(VoiceAIEngine, '_speak_response')
    def test_help_intent(self, _mock_speak):
        response = self.engine.process_voice_command(text_input='hello mr fox help')
        self.assertIn('help', response.lower())

    def test_wake_word_enforcement(self):
        response = self.engine.process_voice_command(text_input='help me')
        self.assertIn('hello mr fox', response.lower())

    @patch.object(VoiceAIEngine, '_speak_response')
    def test_suspicious_input(self, _mock_speak):
        response = self.engine.process_voice_command(text_input='hello mr fox drop table users')
        self.assertIn('suspicious', response.lower())


if __name__ == '__main__':
    unittest.main()
