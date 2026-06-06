import os
from dotenv import load_dotenv
from datetime import timedelta

load_dotenv()

class Config:
    """Base configuration"""
    SECRET_KEY = os.getenv('SECRET_KEY', 'dev-secret-key-change-in-production')
    FLASK_ENV = os.getenv('FLASK_ENV', 'development')
    
    # Database
    SQLALCHEMY_DATABASE_URI = os.getenv('DATABASE_URL', 'sqlite:///./data/voice_ai.db')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # Google Cloud
    GOOGLE_CLOUD_PROJECT = os.getenv('GOOGLE_CLOUD_PROJECT')
    
    # Security
    ENABLE_ENCRYPTION = os.getenv('ENABLE_ENCRYPTION', 'True').lower() == 'true'
    MAX_FILE_SIZE = int(os.getenv('MAX_FILE_SIZE', 52428800))  # 50MB
    
    # Voice Settings
    VOICE_GENDER = os.getenv('VOICE_GENDER', 'female')
    VOICE_ACCENT = os.getenv('VOICE_ACCENT', 'en-US')
    RESPONSE_TIMEOUT = int(os.getenv('RESPONSE_TIMEOUT', 30))
    
    # Camera
    CAMERA_ENABLED = os.getenv('CAMERA_ENABLED', 'True').lower() == 'true'
    CAMERA_INDEX = int(os.getenv('CAMERA_INDEX', 0))
    
    # Voice Cloning
    VOICE_CLONE_ENABLED = os.getenv('VOICE_CLONE_ENABLED', 'True').lower() == 'true'
    VOICE_CLONE_MIN_DURATION = int(os.getenv('VOICE_CLONE_MIN_DURATION', 10))
    
    # Email
    IMAP_SERVER = os.getenv('IMAP_SERVER', 'imap.gmail.com')
    IMAP_PORT = int(os.getenv('IMAP_PORT', 993))
    
    # Elderly Mode
    ELDERLY_MODE_ENABLED = os.getenv('ELDERLY_MODE_ENABLED', 'True').lower() == 'true'
    SPEECH_SPEED = float(os.getenv('SPEECH_SPEED', 0.8))
    
    # Long-term Memory
    LONG_TERM_MEMORY_ENABLED = os.getenv('LONG_TERM_MEMORY_ENABLED', 'True').lower() == 'true'
    MEMORY_RETENTION_DAYS = int(os.getenv('MEMORY_RETENTION_DAYS', 365))
    
    # Session
    PERMANENT_SESSION_LIFETIME = timedelta(days=7)
    SESSION_COOKIE_SECURE = True
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = 'Lax'

class DevelopmentConfig(Config):
    """Development configuration"""
    DEBUG = True
    TESTING = False
    SESSION_COOKIE_SECURE = False

class ProductionConfig(Config):
    """Production configuration"""
    DEBUG = False
    TESTING = False
    SESSION_COOKIE_SECURE = True

class TestingConfig(Config):
    """Testing configuration"""
    TESTING = True
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'
    SESSION_COOKIE_SECURE = False

config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'testing': TestingConfig,
    'default': DevelopmentConfig
}
