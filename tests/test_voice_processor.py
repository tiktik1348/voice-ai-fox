import numpy as np
import unittest
from backend.voice_processor import VoiceProcessor


class VoiceProcessorTests(unittest.TestCase):
    def setUp(self):
        self.processor = VoiceProcessor()

    def test_noise_reduce_empty(self):
        result = self.processor.noise_reduce(np.array([], dtype=np.int16))
        self.assertEqual(result.size, 0)

    def test_change_voice_speed_returns_array(self):
        data = np.zeros(16000, dtype=np.int16)
        result = self.processor.change_voice_speed(data, speed_factor=0.9)
        self.assertIsInstance(result, np.ndarray)

    def test_text_to_speech_without_engine(self):
        self.processor.tts_engine = None
        result = self.processor.text_to_speech('hello world', speak_immediately=True)
        self.assertEqual(result, 'tts_unavailable')


if __name__ == '__main__':
    unittest.main()
