import os
import logging
import numpy as np
from typing import Optional
from datetime import datetime

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class VoiceCloner:
    """
    Voice cloning and voice synthesis
    Allows users to provide a 10-second voice sample for voice customization
    """
    
    def __init__(self):
        self.voice_profiles = {}
        self.sample_rate = 16000
        self.min_duration = 10  # seconds
        self.current_voice = None
    
    def store_voice_sample(self, audio_data: np.ndarray, voice_name: str, 
                          sample_rate: int = 16000) -> bool:
        """
        Store a voice sample for cloning
        Args:
            audio_data: numpy array of audio data
            voice_name: identifier for this voice
            sample_rate: sample rate of audio
        """
        try:
            # Validate duration
            duration = len(audio_data) / sample_rate
            if duration < self.min_duration:
                logger.warning(f"Voice sample too short: {duration}s (minimum: {self.min_duration}s)")
                return False
            
            # Extract voice characteristics
            voice_profile = self._analyze_voice_profile(audio_data, sample_rate)
            voice_profile['name'] = voice_name
            voice_profile['timestamp'] = datetime.now().isoformat()
            voice_profile['duration'] = duration
            
            self.voice_profiles[voice_name] = voice_profile
            logger.info(f"Voice profile stored: {voice_name}")
            
            return True
        except Exception as e:
            logger.error(f"Error storing voice sample: {e}")
            return False
    
    def _analyze_voice_profile(self, audio_data: np.ndarray, sample_rate: int) -> dict:
        """Analyze voice characteristics"""
        try:
            # Basic voice analysis
            pitch = self._estimate_pitch(audio_data, sample_rate)
            energy = np.sqrt(np.mean(audio_data ** 2))
            zero_crossing_rate = self._zero_crossing_rate(audio_data)
            
            profile = {
                'pitch': float(pitch),
                'energy': float(energy),
                'zero_crossing_rate': float(zero_crossing_rate),
                'sample_rate': sample_rate
            }
            
            return profile
        except Exception as e:
            logger.error(f"Error analyzing voice profile: {e}")
            return {}
    
    def _estimate_pitch(self, audio_data: np.ndarray, sample_rate: int) -> float:
        """Estimate fundamental frequency (pitch)"""
        try:
            # Simple pitch estimation using autocorrelation
            correlation = np.correlate(audio_data, audio_data, mode='full')
            correlation = correlation[len(correlation)//2:]
            correlation[0] = 0  # Zero out DC component
            
            # Find first peak after DC component
            diffs = np.diff(correlation)
            start = np.nonzero(diffs > 0)[0]
            if len(start) > 0:
                peak_idx = start[0]
                pitch = sample_rate / peak_idx
                return max(50, min(400, pitch))  # Clamp to reasonable range
            
            return 120.0  # Default pitch
        except Exception as e:
            logger.error(f"Error estimating pitch: {e}")
            return 120.0
    
    def _zero_crossing_rate(self, audio_data: np.ndarray) -> float:
        """Calculate zero crossing rate"""
        return np.sum(np.abs(np.diff(np.sign(audio_data)))) / (2 * len(audio_data))
    
    def set_active_voice(self, voice_name: str) -> bool:
        """Set which voice profile to use"""
        if voice_name in self.voice_profiles:
            self.current_voice = voice_name
            logger.info(f"Active voice set to: {voice_name}")
            return True
        else:
            logger.warning(f"Voice profile not found: {voice_name}")
            return False
    
    def get_voice_list(self) -> list:
        """Get list of stored voice profiles"""
        return [
            {
                'name': name,
                'pitch': profile.get('pitch'),
                'duration': profile.get('duration'),
                'timestamp': profile.get('timestamp')
            }
            for name, profile in self.voice_profiles.items()
        ]
    
    def get_voice_profile(self, voice_name: str) -> Optional[dict]:
        """Get voice profile details"""
        if voice_name in self.voice_profiles:
            return self.voice_profiles[voice_name]
        return None
    
    def delete_voice_profile(self, voice_name: str) -> bool:
        """Delete a voice profile"""
        if voice_name in self.voice_profiles:
            del self.voice_profiles[voice_name]
            if self.current_voice == voice_name:
                self.current_voice = None
            logger.info(f"Voice profile deleted: {voice_name}")
            return True
        return False
    
    def generate_voice_characteristics(self) -> Optional[dict]:
        """Generate voice characteristics for synthesis"""
        if not self.current_voice or self.current_voice not in self.voice_profiles:
            return None
        
        profile = self.voice_profiles[self.current_voice]
        return {
            'pitch': profile.get('pitch', 120),
            'energy': profile.get('energy', 0.5),
            'voice_name': self.current_voice,
            'sample_rate': profile.get('sample_rate', 16000)
        }

# Global voice cloner instance
voice_cloner = VoiceCloner()
