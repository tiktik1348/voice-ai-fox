import json
import sqlite3
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional
from pathlib import Path

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class LongTermMemory:
    """
    Long-term memory system for VoiceAI
    Stores user preferences, schedules, conversation history, and learned patterns
    """
    
    def __init__(self, db_path: str = 'data/memory.db'):
        self.db_path = db_path
        Path(db_path).parent.mkdir(parents=True, exist_ok=True)
        self._init_database()
    
    def _init_database(self):
        """Initialize database schema"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # User preferences
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS user_preferences (
                id INTEGER PRIMARY KEY,
                key TEXT UNIQUE,
                value TEXT,
                created_at TIMESTAMP,
                updated_at TIMESTAMP
            )
        ''')
        
        # Schedules and alarms
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS schedules (
                id INTEGER PRIMARY KEY,
                title TEXT,
                description TEXT,
                scheduled_time TEXT,
                repeat_pattern TEXT,
                enabled BOOLEAN,
                created_at TIMESTAMP,
                updated_at TIMESTAMP
            )
        ''')
        
        # Conversation history
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS conversation_history (
                id INTEGER PRIMARY KEY,
                user_input TEXT,
                ai_response TEXT,
                timestamp TIMESTAMP,
                context TEXT,
                emotion_detected TEXT
            )
        ''')
        
        # User profile
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS user_profile (
                id INTEGER PRIMARY KEY,
                name TEXT,
                age INTEGER,
                accessibility_needs TEXT,
                preferred_theme TEXT,
                voice_clone_profile TEXT,
                elderly_mode BOOLEAN,
                created_at TIMESTAMP,
                updated_at TIMESTAMP
            )
        ''')
        
        # Important dates and reminders
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS reminders (
                id INTEGER PRIMARY KEY,
                title TEXT,
                date TEXT,
                description TEXT,
                priority TEXT,
                completed BOOLEAN,
                created_at TIMESTAMP
            )
        ''')
        
        # Memory entities: people, places, things
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS entities (
                id INTEGER PRIMARY KEY,
                entity_type TEXT,
                value TEXT,
                source TEXT,
                created_at TIMESTAMP,
                updated_at TIMESTAMP
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def set_preference(self, key: str, value: any) -> bool:
        """Set user preference"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute('''
                INSERT OR REPLACE INTO user_preferences (key, value, created_at, updated_at)
                VALUES (?, ?, ?, ?)
            ''', (key, json.dumps(value), datetime.now(), datetime.now()))
            conn.commit()
            conn.close()
            logger.info(f"Preference set: {key}")
            return True
        except Exception as e:
            logger.error(f"Error setting preference: {e}")
            return False
    
    def get_preference(self, key: str, default=None):
        """Get user preference"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute('SELECT value FROM user_preferences WHERE key = ?', (key,))
            result = cursor.fetchone()
            conn.close()
            if result:
                return json.loads(result[0])
            return default
        except Exception as e:
            logger.error(f"Error getting preference: {e}")
            return default
    
    def add_schedule(self, title: str, description: str, scheduled_time: str, 
                     repeat_pattern: str = None, enabled: bool = True) -> int:
        """Add a schedule/alarm"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO schedules (title, description, scheduled_time, repeat_pattern, enabled, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (title, description, scheduled_time, repeat_pattern, enabled, datetime.now(), datetime.now()))
            conn.commit()
            schedule_id = cursor.lastrowid
            conn.close()
            logger.info(f"Schedule added: {title}")
            return schedule_id
        except Exception as e:
            logger.error(f"Error adding schedule: {e}")
            return -1
    
    def get_schedules(self, enabled_only: bool = True) -> List[Dict]:
        """Get all schedules"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            if enabled_only:
                cursor.execute('SELECT * FROM schedules WHERE enabled = 1')
            else:
                cursor.execute('SELECT * FROM schedules')
            schedules = cursor.fetchall()
            conn.close()
            
            result = []
            for schedule in schedules:
                result.append({
                    'id': schedule[0],
                    'title': schedule[1],
                    'description': schedule[2],
                    'scheduled_time': schedule[3],
                    'repeat_pattern': schedule[4],
                    'enabled': schedule[5]
                })
            return result
        except Exception as e:
            logger.error(f"Error getting schedules: {e}")
            return []
    
    def store_conversation(self, user_input: str, ai_response: str, context: str = None, emotion: str = None):
        """Store conversation for learning and context"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO conversation_history (user_input, ai_response, timestamp, context, emotion_detected)
                VALUES (?, ?, ?, ?, ?)
            ''', (user_input, ai_response, datetime.now(), context, emotion))
            conn.commit()
            conn.close()
            logger.info("Conversation stored")
        except Exception as e:
            logger.error(f"Error storing conversation: {e}")
    
    def get_conversation_history(self, limit: int = 50, days: int = 30) -> List[Dict]:
        """Get recent conversation history"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cutoff_date = datetime.now() - timedelta(days=days)
            cursor.execute('''
                SELECT * FROM conversation_history 
                WHERE timestamp > ? 
                ORDER BY timestamp DESC 
                LIMIT ?
            ''', (cutoff_date.isoformat(), limit))
            conversations = cursor.fetchall()
            conn.close()
            
            result = []
            for conv in conversations:
                result.append({
                    'id': conv[0],
                    'user_input': conv[1],
                    'ai_response': conv[2],
                    'timestamp': conv[3],
                    'context': conv[4],
                    'emotion': conv[5]
                })
            return result
        except Exception as e:
            logger.error(f"Error getting conversation history: {e}")
            return []
    
    def set_user_profile(self, name: str, age: int = None, accessibility_needs: str = None,
                        preferred_theme: str = None, elderly_mode: bool = False) -> bool:
        """Set user profile information"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute('''
                INSERT OR REPLACE INTO user_profile (name, age, accessibility_needs, preferred_theme, elderly_mode, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (name, age, accessibility_needs, preferred_theme, elderly_mode, datetime.now(), datetime.now()))
            conn.commit()
            conn.close()
            logger.info(f"User profile updated: {name}")
            return True
        except Exception as e:
            logger.error(f"Error setting user profile: {e}")
            return False
    
    def get_user_profile(self) -> Optional[Dict]:
        """Get user profile"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute('SELECT * FROM user_profile LIMIT 1')
            profile = cursor.fetchone()
            conn.close()
            
            if profile:
                return {
                    'id': profile[0],
                    'name': profile[1],
                    'age': profile[2],
                    'accessibility_needs': profile[3],
                    'preferred_theme': profile[4],
                    'voice_clone_profile': profile[5],
                    'elderly_mode': profile[6]
                }
            return None
        except Exception as e:
            logger.error(f"Error getting user profile: {e}")
            return None
    
    def remember_entity(self, value: str, entity_type: str = 'thing', source: str = None) -> bool:
        """Remember a person, place, or thing"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO entities (entity_type, value, source, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?)
            ''', (entity_type, value, source or 'voice', datetime.now(), datetime.now()))
            conn.commit()
            conn.close()
            logger.info(f"Remembered entity: {value} ({entity_type})")
            return True
        except Exception as e:
            logger.error(f"Error remembering entity: {e}")
            return False

    def forget_entity(self, value: str) -> bool:
        """Forget a remembered entity"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute('DELETE FROM entities WHERE value = ?', (value,))
            conn.commit()
            conn.close()
            logger.info(f"Forgot entity: {value}")
            return True
        except Exception as e:
            logger.error(f"Error forgetting entity: {e}")
            return False

    def get_entities(self, entity_type: str = None) -> List[Dict]:
        """List remembered entities"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            if entity_type:
                cursor.execute('SELECT entity_type, value, source, created_at FROM entities WHERE entity_type = ?', (entity_type,))
            else:
                cursor.execute('SELECT entity_type, value, source, created_at FROM entities')
            entities = cursor.fetchall()
            conn.close()

            return [
                {
                    'entity_type': row[0],
                    'value': row[1],
                    'source': row[2],
                    'created_at': row[3]
                }
                for row in entities
            ]
        except Exception as e:
            logger.error(f"Error getting entities: {e}")
            return []

    def cleanup_old_data(self, days: int = 365):
        """Clean up old data beyond retention period"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cutoff_date = datetime.now() - timedelta(days=days)
            
            cursor.execute('DELETE FROM conversation_history WHERE timestamp < ?', (cutoff_date.isoformat(),))
            cursor.execute('DELETE FROM reminders WHERE created_at < ?', (cutoff_date.isoformat(),))
            cursor.execute('DELETE FROM entities WHERE created_at < ?', (cutoff_date.isoformat(),))
            
            conn.commit()
            deleted = cursor.rowcount
            conn.close()
            logger.info(f"Cleaned up {deleted} old records")
        except Exception as e:
            logger.error(f"Error cleaning up data: {e}")

# Global memory instance
memory = LongTermMemory()
