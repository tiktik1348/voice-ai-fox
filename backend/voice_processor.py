import os
import io
import numpy as np
import speech_recognition as sr
import pyttsx3
import librosa
import soundfile as sf
import logging
from typing import Optional, Tuple
from datetime import datetime

from backend.security import security_manager

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class VoiceProcessor:
    """
    Advanced voice processing for input/output
    Handles speech recognition, text-to-speech, and voice analysis
    """
    
    def __init__(self, voice_gender: str = 'female', language: str = 'en-US'):
        self.recognizer = sr.Recognizer()
        self.voice_gender = voice_gender
        self.language = language
        self.sample_rate = 16000
        self.tts_engine = None

        # Initialize text-to-speech engine if available
        try:
            self.tts_engine = pyttsx3.init()
        except Exception as e:
            logger.warning(f"TTS engine initialization failed: {e}")
            self.tts_engine = None

        # Configure TTS engine
        self._setup_tts_engine()
        
    def _setup_tts_engine(self):
        """Setup text-to-speech engine"""
        if self.tts_engine is None:
            logger.info("TTS engine unavailable, voice synthesis disabled.")
            return
        try:
            voices = self.tts_engine.getProperty('voices')
            if self.voice_gender.lower() == 'female' and len(voices) > 0:
                self.tts_engine.setProperty('voice', voices[1].id)
            elif self.voice_gender.lower() == 'male' and len(voices) > 0:
                self.tts_engine.setProperty('voice', voices[0].id)
            
            self.tts_engine.setProperty('rate', 150)
            self.tts_engine.setProperty('volume', 1.0)
        except Exception as e:
            logger.warning(f"TTS engine setup issue: {e}")
    
    def record_audio(self, duration: int = 10, device_index: int = None) -> Optional[Tuple[np.ndarray, int]]:
        """
        Record audio from microphone
        Returns: (audio_data, sample_rate) or None
        """
        try:
            with sr.Microphone(device_index=device_index) as source:
                logger.info(f"Recording audio for {duration} seconds...")
                self.recognizer.adjust_for_ambient_noise(source, duration=1)
                audio = self.recognizer.listen(source, timeout=duration+5, phrase_time_limit=duration)
                
                # Convert to numpy array
                audio_data = np.frombuffer(audio.get_raw_data(), dtype=np.int16)
                logger.info("Audio recording completed")
                return audio_data, self.sample_rate
        except Exception as e:
            logger.error(f"Error recording audio: {e}")
            return None
    
    def speech_to_text(self, audio_data: np.ndarray = None, use_microphone: bool = True) -> Optional[str]:
        """
        Convert speech to text
        Supports offline recognition when possible and noise filtering.
        """
        try:
            if use_microphone:
                with sr.Microphone() as source:
                    logger.info("Listening for speech...")
                    self.recognizer.adjust_for_ambient_noise(source, duration=1)
                    audio = self.recognizer.listen(source, timeout=10)
            else:
                if audio_data is None:
                    return None
                audio = sr.AudioData(audio_data.tobytes(), self.sample_rate, 2)
            
            logger.info("Processing speech to text...")
            text = self._recognize_with_fallback(audio)
            logger.info(f"Recognized: {text}")
            return text
        except sr.UnknownValueError:
            logger.warning("Could not understand audio")
            return None
        except sr.RequestError as e:
            logger.error(f"Speech recognition API error: {e}")
            return None
        except Exception as e:
            logger.error(f"Error in speech to text: {e}")
            return None

    def _recognize_with_fallback(self, audio: sr.AudioData) -> Optional[str]:
        """Attempt offline recognition first, then fall back to Google."""
        try:
            return self.recognizer.recognize_sphinx(audio, language=self.language)
        except Exception as e:
            logger.info(f"Offline recognition unavailable or failed: {e}")
            return self.recognizer.recognize_google(audio, language=self.language)
    
    def text_to_speech(self, text: str, output_file: Optional[str] = None, 
                       speak_immediately: bool = True) -> Optional[str]:
        """
        Convert text to speech
        Args:
            text: Text to convert
            output_file: Path to save audio file (optional)
            speak_immediately: Whether to play audio immediately
        """
        if self.tts_engine is None:
            logger.warning("TTS engine unavailable, skipping speech synthesis.")
            if output_file:
                logger.info("Output file requested but TTS engine unavailable.")
                return None
            return "tts_unavailable"

        try:
            logger.info(f"Converting to speech: {text[:50]}...")
            
            if output_file:
                self.tts_engine.save_to_file(text, output_file)
                self.tts_engine.runAndWait()
                logger.info(f"Audio saved to {output_file}")
                return output_file
            elif speak_immediately:
                self.tts_engine.say(text)
                self.tts_engine.runAndWait()
                logger.info("Audio played")
                return "audio_played"
            else:
                return "text_queued"
        except Exception as e:
            logger.error(f"Error in text to speech: {e}")
            return None
    
    def analyze_voice(self, audio_data: np.ndarray) -> dict:
        """
        Analyze voice characteristics
        Returns: pitch, energy, MFCCs for voice analysis
        """
        try:
            cleaned = self.noise_reduce(audio_data)
            mfcc = librosa.feature.mfcc(y=cleaned.astype(float), sr=self.sample_rate, n_mfcc=13)
            pitch = float(np.mean(librosa.yin(cleaned.astype(float), fmin=75, fmax=600, sr=self.sample_rate)))
            energy = float(np.sum(cleaned.astype(float) ** 2) / max(len(cleaned), 1))
            
            return {
                'pitch': float(pitch),
                'energy': float(energy),
                'mfcc_mean': float(np.mean(mfcc)),
                'mfcc_std': float(np.std(mfcc))
            }
        except Exception as e:
            logger.error(f"Error analyzing voice: {e}")
            return {}

    def analyze_emotion(self, audio_data: np.ndarray) -> str:
        """Detect simple emotion from voice energy and pitch."""
        features = self.analyze_voice(audio_data)
        pitch = features.get('pitch', 0)
        energy = features.get('energy', 0)

        if pitch > 220 and energy > 1e7:
            return 'excited'
        if pitch > 170 and energy > 4e6:
            return 'happy'
        if pitch < 120 and energy < 2e6:
            return 'sad'
        if energy < 5e5:
            return 'calm'
        if energy > 8e6:
            return 'angry'
        return 'neutral'

    def noise_reduce(self, audio_data: np.ndarray) -> np.ndarray:
        """Apply a light noise reduction filter."""
        try:
            if len(audio_data) == 0:
                return audio_data
            waveform = audio_data.astype(float)
            filtered = librosa.effects.preemphasis(waveform)
            return np.clip(filtered, -32768, 32767).astype(np.int16)
        except Exception as e:
            logger.error(f"Error reducing noise: {e}")
            return audio_data

    def save_encrypted_audio(self, audio_data: np.ndarray, file_path: str) -> bool:
        """Save audio as encrypted file."""
        try:
            import io as _io
            buffer = _io.BytesIO()
            sf.write(buffer, audio_data.astype(np.float32), self.sample_rate, format='WAV')
            encrypted = security_manager.encrypt_binary_data(buffer.getvalue())
            os.makedirs(os.path.dirname(file_path), exist_ok=True)
            with open(file_path, 'wb') as f:
                f.write(encrypted)
            logger.info(f"Encrypted audio saved: {file_path}")
            return True
        except Exception as e:
            logger.error(f"Error saving encrypted audio: {e}")
            return False
    
    def save_audio(self, audio_data: np.ndarray, file_path: str) -> bool:
        """Save audio to file"""
        try:
            sf.write(file_path, audio_data, self.sample_rate)
            logger.info(f"Audio saved: {file_path}")
            return True
        except Exception as e:
            logger.error(f"Error saving audio: {e}")
            return False
    
    def load_audio(self, file_path: str) -> Optional[Tuple[np.ndarray, int]]:
        """Load audio from file"""
        try:
            audio_data, sr_loaded = librosa.load(file_path, sr=self.sample_rate)
            logger.info(f"Audio loaded: {file_path}")
            return (audio_data * 32767).astype(np.int16), sr_loaded
        except Exception as e:
            logger.error(f"Error loading audio: {e}")
            return None
    
    def change_voice_speed(self, audio_data: np.ndarray, speed_factor: float = 0.8) -> np.ndarray:
        """
        Change voice speed for accessibility (elderly mode)
        speed_factor < 1.0 = slower, > 1.0 = faster
        """
        try:
            # Stretch the audio
            stretched = librosa.effects.time_stretch(audio_data.astype(float), rate=speed_factor)
            return (stretched * 32767).astype(np.int16)
        except Exception as e:
            logger.error(f"Error changing voice speed: {e}")
            return audio_data

# Global voice processor instance
voice_processor = VoiceProcessor()
