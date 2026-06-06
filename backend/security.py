import os
import logging
from datetime import datetime
from cryptography.fernet import Fernet
import hashlib
import json
import base64

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class SecurityManager:
    """
    Comprehensive security manager for VoiceAI
    Handles encryption, secure storage, and threat detection
    """
    
    def __init__(self):
        self.key = self._load_or_create_key()
        self.cipher = Fernet(self.key)
        self.threat_log = []
        self.failed_attempts = {}
        self.sandbox_enabled = os.getenv('SANDBOX_ENABLED', 'True').lower() == 'true'
        
    def _load_or_create_key(self):
        """Load encryption key or create new one"""
        key_path = 'config/encryption.key'
        if os.path.exists(key_path):
            with open(key_path, 'rb') as f:
                return f.read()
        else:
            key = Fernet.generate_key()
            os.makedirs('config', exist_ok=True)
            with open(key_path, 'wb') as f:
                f.write(key)
            logger.info("New encryption key generated")
            return key
    
    def encrypt_data(self, data: str) -> str:
        """Encrypt sensitive data"""
        if isinstance(data, str):
            data = data.encode()
        encrypted = self.cipher.encrypt(data)
        return encrypted.decode()
    
    def decrypt_data(self, encrypted_data: str) -> str:
        """Decrypt sensitive data"""
        if isinstance(encrypted_data, str):
            encrypted_data = encrypted_data.encode()
        decrypted = self.cipher.decrypt(encrypted_data)
        return decrypted.decode()

    def encrypt_binary_data(self, data: bytes) -> bytes:
        """Encrypt binary data like audio recordings"""
        return self.cipher.encrypt(data)

    def decrypt_binary_data(self, encrypted_data: bytes) -> bytes:
        """Decrypt binary data"""
        return self.cipher.decrypt(encrypted_data)
    
    def hash_password(self, password: str) -> str:
        """Hash password with salt"""
        salt = os.urandom(32)
        pwdhash = hashlib.pbkdf2_hmac('sha256', password.encode(), salt, 100000)
        return salt.hex() + pwdhash.hex()
    
    def verify_password(self, stored_hash: str, provided_password: str) -> bool:
        """Verify password against hash"""
        salt = bytes.fromhex(stored_hash[:64])
        stored_pwdhash = bytes.fromhex(stored_hash[64:])
        pwdhash = hashlib.pbkdf2_hmac('sha256', provided_password.encode(), salt, 100000)
        return pwdhash == stored_pwdhash
    
    def compute_sha256(self, file_path: str) -> str:
        """Compute SHA-256 hash for a file"""
        sha256 = hashlib.sha256()
        with open(file_path, 'rb') as f:
            for chunk in iter(lambda: f.read(8192), b''):
                sha256.update(chunk)
        return sha256.hexdigest()

    def is_sandboxed(self) -> bool:
        """Check whether runtime is operating in a sandbox-friendly environment"""
        return self.sandbox_enabled
    
    def detect_threats(self, input_data: str) -> dict:
        """Detect potential threats in input"""
        threats = {
            'detected': False,
            'threat_types': [],
            'severity': 'low'
        }
        
        # SQL Injection patterns
        sql_patterns = ['DROP', 'DELETE', 'INSERT', 'UPDATE', 'SELECT', '--', '/*', '*/']
        if any(pattern in input_data.upper() for pattern in sql_patterns):
            threats['detected'] = True
            threats['threat_types'].append('SQL_INJECTION')
            threats['severity'] = 'high'
        
        # Command injection patterns
        cmd_patterns = ['bash', 'cmd', '&&', '|', ';', '`', '$()']
        if any(pattern in input_data for pattern in cmd_patterns):
            threats['detected'] = True
            threats['threat_types'].append('COMMAND_INJECTION')
            threats['severity'] = 'high'
        
        # Path traversal
        if '..' in input_data or '~/' in input_data:
            threats['detected'] = True
            threats['threat_types'].append('PATH_TRAVERSAL')
            threats['severity'] = 'medium'
        
        if threats['detected']:
            self._log_threat(input_data, threats)
        
        return threats

    def get_sandbox_report(self) -> dict:
        """Return sandbox and runtime protection status"""
        return {
            'sandbox_enabled': self.sandbox_enabled,
            'runtime_safe': self.sandbox_enabled,
            'timestamp': datetime.now().isoformat()
        }
    
    def _log_threat(self, input_data: str, threats: dict):
        """Log detected threats"""
        log_entry = {
            'timestamp': datetime.now().isoformat(),
            'threats': threats,
            'input_preview': input_data[:50]
        }
        self.threat_log.append(log_entry)
        logger.warning(f"Threat detected: {threats}")
    
    def check_rate_limit(self, identifier: str, max_attempts: int = 5, window: int = 300) -> bool:
        """Rate limiting to prevent brute force"""
        now = datetime.now().timestamp()
        
        if identifier not in self.failed_attempts:
            self.failed_attempts[identifier] = []
        
        # Remove old attempts
        self.failed_attempts[identifier] = [
            t for t in self.failed_attempts[identifier] if now - t < window
        ]
        
        if len(self.failed_attempts[identifier]) >= max_attempts:
            logger.warning(f"Rate limit exceeded for {identifier}")
            return False
        
        return True
    
    def record_failed_attempt(self, identifier: str):
        """Record failed authentication attempt"""
        now = datetime.now().timestamp()
        if identifier not in self.failed_attempts:
            self.failed_attempts[identifier] = []
        self.failed_attempts[identifier].append(now)
    
    def get_security_report(self) -> dict:
        """Generate security report"""
        return {
            'total_threats_detected': len(self.threat_log),
            'recent_threats': self.threat_log[-10:],
            'encryption_enabled': True,
            'timestamp': datetime.now().isoformat()
        }

# Global security manager instance
security_manager = SecurityManager()
