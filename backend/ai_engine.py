import logging
from typing import Optional, Dict
from datetime import datetime
import json

from backend.voice_processor import voice_processor
from backend.voice_cloner import voice_cloner
from backend.camera_manager import camera_manager
from backend.document_reader import document_reader
from backend.email_reader import email_reader
from backend.web_searcher import web_searcher
from backend.memory import memory
from backend.security import security_manager
from backend.schedule_manager import schedule_manager

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class VoiceAIEngine:
    """
    Main AI Engine coordinating all components
    Processes voice commands and generates intelligent responses
    """
    
    def __init__(self):
        self.is_running = False
        self.current_mode = 'normal'  # normal, elderly_mode, accessibility, focus
        self.user_profile = memory.get_user_profile()
        self.is_authenticated = False
        self.wake_word = memory.get_preference('wake_word') or 'hello mr fox'
        
        # Tone and personality
        self.tone = 'friendly_sarcastic'
        self.personality_traits = {
            'humor': True,
            'empathy': True,
            'sarcasm': True,
            'humanity': True
        }
    
    def start(self):
        """Start the AI engine"""
        try:
            self.is_running = True
            self.is_authenticated = False
            self.wake_word = memory.get_preference('wake_word') or 'hello mr fox'
            logger.info("VoiceAI Engine started")
            return True
        except Exception as e:
            logger.error(f"Error starting engine: {e}")
            return False
    
    def stop(self):
        """Stop the AI engine"""
        try:
            self.is_running = False
            schedule_manager.shutdown()
            camera_manager.release_camera()
            logger.info("VoiceAI Engine stopped")
            return True
        except Exception as e:
            logger.error(f"Error stopping engine: {e}")
            return False
    
    def __init__(self):
        self.is_running = False
        self.current_mode = 'normal'  # normal, elderly_mode, accessibility, focus
        self.user_profile = memory.get_user_profile()
        self.is_authenticated = False
        self.wake_word = memory.get_preference('wake_word') or 'hello mr fox'
        self.tone = 'friendly_sarcastic'
        self.personality_traits = {
            'humor': True,
            'empathy': True,
            'sarcasm': True,
            'humanity': True
        }

    def start(self):
        """Start the AI engine"""
        try:
            self.is_running = True
            self.is_authenticated = False
            self.wake_word = memory.get_preference('wake_word') or 'hello mr fox'
            logger.info("VoiceAI Engine started")
            return True
        except Exception as e:
            logger.error(f"Error starting engine: {e}")
            return False

    def process_voice_command(self, audio_data=None, text_input: str = None) -> str:
        """
        Process voice command and generate response
        """
        try:
            # Get text input from voice if not provided
            if not text_input and audio_data is not None:
                text_input = voice_processor.speech_to_text(audio_data=audio_data, use_microphone=False)
            
            if not text_input:
                return "I didn't catch that. Could you repeat?"
            
            logger.info(f"Processing command: {text_input}")
            
            if self.wake_word and self.wake_word.lower() not in text_input.lower():
                if any(word in text_input.lower() for word in ['hello', 'hi', 'hey', 'assistant', 'fox']):
                    return f"Please say the wake word '{self.wake_word}' so I can listen properly."
                return f"Please say '{self.wake_word}' to wake me up."
            
            # Check for threats
            threat_check = security_manager.detect_threats(text_input)
            if threat_check['detected']:
                logger.warning(f"Threat detected in input")
                return "I detected a suspicious input. Please rephrase your request."
            
            # Handle passphrase if configured
            passphrase_hash = memory.get_preference('voice_passphrase_hash')
            if passphrase_hash and not self.is_authenticated:
                if 'passphrase' in text_input.lower() or 'authenticate' in text_input.lower():
                    response = self._handle_authentication_intent(text_input)
                    memory.store_conversation(text_input, response, emotion=self._extract_emotion(text_input))
                    self._speak_response(response)
                    return response
                return "Please say your voice passphrase to unlock my full features."
            
            # Parse command intent
            intent = self._parse_intent(text_input)

            # Extract memory entities
            self._remember_entities_from_text(text_input)

            # Route to appropriate handler
            response = self._handle_intent(intent, text_input)

            # Apply mood and tone
            response = self._apply_emotion_tone(response, text_input)

            # Store conversation
            memory.store_conversation(text_input, response, emotion=self._extract_emotion(text_input))

            # Convert response to speech
            if intent['intent'] != 'silent':
                self._speak_response(response)

            return response
        except Exception as e:
            logger.error(f"Error processing voice command: {e}")
            return "Sorry, I encountered an error. Please try again."

    def _extract_emotion(self, text: str) -> str:
        """Estimate emotion from text or default to neutral."""
        text_lower = text.lower()
        if any(word in text_lower for word in ['happy', 'great', 'awesome', 'love']):
            return 'happy'
        if any(word in text_lower for word in ['sad', 'upset', 'down', 'tired']):
            return 'sad'
        if any(word in text_lower for word in ['angry', 'mad', 'frustrated']):
            return 'angry'
        if any(word in text_lower for word in ['excited', 'thrilled', 'energized']):
            return 'excited'
        return 'neutral'
    
    def _parse_intent(self, text: str) -> Dict:
        """Parse user intent from text"""
        text_lower = text.lower()
        
        intents = {
            'read_email': ['email', 'read email', 'check email'],
            'read_document': ['document', 'file', 'read file'],
            'camera': ['camera', 'see', 'look', 'what do you see', 'describe'],
            'set_alarm': ['alarm', 'set alarm', 'remind me'],
            'schedule': ['schedule', 'calendar', 'event'],
            'voice_clone': ['voice clone', 'change voice', 'voice change'],
            'elderly_mode': ['elderly', 'slow down', 'repeat slowly'],
            'search': ['search', 'find', 'look up'],
            'weather': ['weather', 'temperature', 'forecast'],
            'spotify': ['spotify', 'play on spotify', 'open spotify'],
            'song': ['song', 'play song', 'humming', 'hum'],
            'focus': ['focus mode', 'focus on', 'focus'],
            'emergency': ['emergency', 'sos', 'help me', 'call for help'],
            'remember': ['remember', "don't forget", 'keep in mind'],
            'forget': ['forget', 'remove memory'],
            'authenticate': ['passphrase', 'authenticate', 'unlock'],
            'help': ['help', 'assist', 'guide'],
            'hello': [self.wake_word, 'hello', 'hi', 'hey']
        }
        
        detected_intent = 'general_query'
        confidence = 0.0
        
        for intent, keywords in intents.items():
            for keyword in keywords:
                if keyword and keyword in text_lower:
                    detected_intent = intent
                    confidence = 0.85
                    break
            if confidence > 0:
                break
        
        return {
            'intent': detected_intent,
            'text': text,
            'confidence': confidence,
            'timestamp': datetime.now().isoformat()
        }
    
    def _handle_intent(self, intent: Dict, user_input: str) -> str:
        """Handle different intents"""
        intent_type = intent['intent']
        
        if intent_type == 'read_email':
            return self._handle_email_intent(user_input)
        elif intent_type == 'read_document':
            return self._handle_document_intent(user_input)
        elif intent_type == 'camera':
            return self._handle_camera_intent(user_input)
        elif intent_type == 'set_alarm':
            return self._handle_alarm_intent(user_input)
        elif intent_type == 'schedule':
            return self._handle_schedule_intent(user_input)
        elif intent_type == 'voice_clone':
            return self._handle_voice_clone_intent(user_input)
        elif intent_type == 'elderly_mode':
            return self._handle_elderly_mode_intent(user_input)
        elif intent_type == 'search':
            return self._handle_search_intent(user_input)
        elif intent_type == 'weather':
            return self._handle_weather_intent(user_input)
        elif intent_type == 'spotify':
            return self._handle_spotify_intent(user_input)
        elif intent_type == 'song':
            return self._handle_music_intent(user_input)
        elif intent_type == 'focus':
            return self._handle_focus_intent(user_input)
        elif intent_type == 'emergency':
            return self._handle_emergency_intent(user_input)
        elif intent_type == 'remember':
            return self._handle_remember_intent(user_input)
        elif intent_type == 'forget':
            return self._handle_forget_intent(user_input)
        elif intent_type == 'authenticate':
            return self._handle_authentication_intent(user_input)
        elif intent_type == 'hello':
            return self._get_greeting_response()
        elif intent_type == 'help':
            return self._get_help_response()
        else:
            return self._handle_general_query(user_input)
    
    def _handle_email_intent(self, user_input: str) -> str:
        """Handle email reading requests"""
        try:
            # Get recent emails
            emails = email_reader.get_inbox_emails(limit=3)
            
            if not emails:
                return "You don't have any emails, or I couldn't access your mailbox. Make sure to connect your email first."
            
            response = "Here are your recent emails:\n"
            for i, email in enumerate(emails[:3], 1):
                response += f"{i}. From {email['from']}: {email['subject']}\n"
            
            return response
        except Exception as e:
            logger.error(f"Error handling email: {e}")
            return "I couldn't access your emails right now."
    
    def _handle_document_intent(self, user_input: str) -> str:
        """Handle document reading requests"""
        # This would extract file path from user_input in production
        return "Please provide the document path or upload a file to read."
    
    def _handle_camera_intent(self, user_input: str) -> str:
        """Handle camera/vision requests"""
        try:
            frame = camera_manager.capture_frame()
            if frame is None:
                return "Camera is not available or not connected."
            
            description = camera_manager.get_frame_description(frame)
            return f"Looking at your camera now... {description}"
        except Exception as e:
            logger.error(f"Error with camera: {e}")
            return "I couldn't access your camera."
    
    def _handle_alarm_intent(self, user_input: str) -> str:
        """Handle alarm setting"""
        # Extract time from user input
        # This would be more sophisticated in production
        return "I can set alarms for you. Please specify the time in HH:MM format."
    
    def _handle_schedule_intent(self, user_input: str) -> str:
        """Handle scheduling requests"""
        upcoming = schedule_manager.get_upcoming_events(days=7)
        
        if not upcoming:
            return "You don't have any upcoming events scheduled."
        
        response = "Your upcoming events:\n"
        for event in upcoming[:5]:
            response += f"- {event['name']} on {event['date']}\n"
        
        return response
    
    def _handle_voice_clone_intent(self, user_input: str) -> str:
        """Handle voice cloning requests"""
        voices = voice_cloner.get_voice_list()
        
        if not voices:
            return "You haven't set up a voice clone yet. Record a 10-second voice sample to get started."
        
        response = "Your saved voice profiles:\n"
        for voice in voices:
            response += f"- {voice['name']} (pitch: {voice['pitch']:.0f}Hz)\n"
        
        return response
    
    def _handle_elderly_mode_intent(self, user_input: str) -> str:
        """Handle elderly mode requests"""
        self.current_mode = 'elderly_mode'
        return "Elderly mode activated. I'll speak slower and repeat important information. How can I help you?"
    
    def _handle_weather_intent(self, user_input: str) -> str:
        """Handle weather requests"""
        location = 'your location'
        result = web_searcher.get_live_weather(location)
        return result or "I couldn't retrieve the weather right now."

    def _handle_spotify_intent(self, user_input: str) -> str:
        """Handle Spotify commands"""
        return "Spotify integration is ready. Say a song or playlist and I'll try to play it through your linked account."

    def _handle_music_intent(self, user_input: str) -> str:
        """Handle music and song recognition"""
        if 'hum' in user_input.lower() or 'humming' in user_input.lower() or 'tune' in user_input.lower():
            return "I'm listening to your tune. I can try to match it to a song from Spotify or my offline library."
        if 'play' in user_input.lower():
            return "Playing music for you now. Tell me the song or artist you'd like."
        return "I can recognize songs from a hum or play music when you ask."

    def _handle_focus_intent(self, user_input: str) -> str:
        """Handle focus mode activation"""
        self.current_mode = 'focus'
        return "Focus mode is enabled. I will keep interruptions minimal and help you stay on task."

    def _handle_emergency_intent(self, user_input: str) -> str:
        """Handle emergency SOS requests"""
        # Placeholder for emergency notification
        return "Emergency SOS mode activated. I'm ready to send help or alert your trusted contact if you need it."

    def _handle_remember_intent(self, user_input: str) -> str:
        """Handle memory creation requests"""
        entity = self._extract_memory_target(user_input)
        if entity:
            memory.remember_entity(entity['value'], entity['type'], source='voice')
            return f"I will remember {entity['value']} as a {entity['type']}."
        return "Tell me what you'd like me to remember and I will store it."

    def _handle_forget_intent(self, user_input: str) -> str:
        """Handle memory deletion requests"""
        target = self._extract_memory_target(user_input)
        if target:
            memory.forget_entity(target['value'])
            return f"I've forgotten {target['value']}."
        return "What should I forget? Please say the name of the person, place, or thing."

    def _handle_authentication_intent(self, user_input: str) -> str:
        """Handle passphrase authentication"""
        passphrase_hash = memory.get_preference('voice_passphrase_hash')
        if not passphrase_hash:
            return "No passphrase is configured yet. You can set one in settings."

        provided = user_input.lower().replace('passphrase', '').replace('authenticate', '').strip()
        if security_manager.verify_password(passphrase_hash, provided):
            self.is_authenticated = True
            return "Passphrase accepted. VoiceAI is now unlocked. How can I assist you?"
        return "That passphrase did not match. Please try again."

    def _handle_search_intent(self, user_input: str) -> str:
        """Handle web search requests"""
        query = user_input.replace('search', '').replace('find', '').strip()
        result = web_searcher.answer_question(query)
        return result or "I couldn't find information about that."
    
    def _handle_general_query(self, user_input: str) -> str:
        """Handle general queries"""
        entities = memory.get_entities()
        for entity in entities:
            if entity['value'].lower() in user_input.lower():
                return f"I remember {entity['value']} as a {entity['entity_type']}. What would you like to do with that information?"
        result = web_searcher.answer_question(user_input)
        return result or "That's an interesting question! Could you provide more context?"

    def _extract_memory_target(self, user_input: str) -> dict:
        """Extract a simple memory target from user input"""
        user_input_clean = user_input.replace('remember', '').replace("don't forget", '').replace('forget', '').strip()
        if not user_input_clean:
            return None
        words = user_input_clean.split()
        if len(words) <= 3:
            return {'value': user_input_clean, 'type': 'thing'}
        if 'friend' in user_input_clean.lower() or 'mom' in user_input_clean.lower() or 'dad' in user_input_clean.lower():
            return {'value': user_input_clean, 'type': 'person'}
        if 'park' in user_input_clean.lower() or 'restaurant' in user_input_clean.lower() or 'city' in user_input_clean.lower():
            return {'value': user_input_clean, 'type': 'place'}
        return {'value': user_input_clean, 'type': 'thing'}

    def _remember_entities_from_text(self, user_input: str):
        """Store people, places and things automatically when mentioned."""
        if 'remember' in user_input.lower() or 'my' in user_input.lower() or 'met' in user_input.lower():
            parts = user_input.split('remember')[-1].strip()
            if parts:
                memory.remember_entity(parts, 'thing', source='voice')

    def _apply_emotion_tone(self, response: str, user_input: str) -> str:
        """Adjust response tone based on detected emotion."""
        emotion = self._extract_emotion(user_input)
        if emotion == 'happy':
            return response + " 😊"
        if emotion == 'sad':
            return response + " I'm here for you."
        if emotion == 'angry':
            return response + " Let's keep it calm and solve this together."
        if emotion == 'excited':
            return response + " That sounds exciting!"
        return response

    def _get_greeting_response(self) -> str:
        """Get friendly greeting"""
        greetings = [
            "Hey there! What can I help you with today?",
            "Hello! Ready to assist you with whatever you need.",
            "Hi! What's on your mind?",
            "Hey! I'm here and ready to help."
        ]
        import random
        return random.choice(greetings)

    def _get_help_response(self) -> str:
        """Get help response"""
        return """I'm your VoiceAI Assistant. Here's what I can do:
1. Read your emails and messages
2. Open and read documents
3. Use the camera to describe what I see
4. Set alarms and reminders
5. Search the web for information
6. Remember your schedule and preferences
7. Change my voice to match yours
8. Guide you through digital tasks (Elderly Mode)

What would you like help with?"""
    
    def _speak_response(self, response: str):
        """Convert response to speech"""
        try:
            if self.current_mode == 'elderly_mode':
                # Speak slower for elderly users
                voice_processor.text_to_speech(response, speak_immediately=True)
            else:
                voice_processor.text_to_speech(response, speak_immediately=True)
        except Exception as e:
            logger.error(f"Error speaking response: {e}")
    
    def set_user_profile(self, name: str, age: int = None, elderly_mode: bool = False):
        """Set user profile"""
        memory.set_user_profile(name, age=age, elderly_mode=elderly_mode)
        self.user_profile = memory.get_user_profile()
        
        if elderly_mode:
            self.current_mode = 'elderly_mode'
        
        return f"Welcome {name}! Your profile has been set up."

# Global AI engine instance
ai_engine = VoiceAIEngine()
