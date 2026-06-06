import imaplib
import email
from email.header import decode_header
import logging
from typing import List

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class EmailReader:
    """
    Read emails from IMAP servers
    Supports Gmail and other IMAP-compatible services
    """
    
    def __init__(self, email_address: str = None, password: str = None, 
                 imap_server: str = 'imap.gmail.com', imap_port: int = 993):
        self.email_address = email_address
        self.password = password
        self.imap_server = imap_server
        self.imap_port = imap_port
        self.imap_connection = None
    
    def connect(self, email_address: str, password: str) -> bool:
        """Connect to email server"""
        try:
            self.email_address = email_address
            self.password = password
            
            self.imap_connection = imaplib.IMAP4_SSL(self.imap_server, self.imap_port)
            self.imap_connection.login(email_address, password)
            
            logger.info(f"Connected to email: {email_address}")
            return True
        except Exception as e:
            logger.error(f"Error connecting to email: {e}")
            return False
    
    def get_inbox_emails(self, limit: int = 10) -> List[dict]:
        """Get recent emails from inbox"""
        try:
            if not self.imap_connection:
                logger.warning("Not connected to email server")
                return []
            
            self.imap_connection.select('INBOX')
            _, message_numbers = self.imap_connection.search(None, 'ALL')
            
            emails = []
            message_ids = message_numbers[0].split()[-limit:]
            
            for message_id in message_ids:
                _, message_data = self.imap_connection.fetch(message_id, '(RFC822)')
                message = email.message_from_bytes(message_data[0][1])
                
                email_info = {
                    'from': message['From'],
                    'subject': self._decode_header(message['Subject']),
                    'date': message['Date'],
                    'body': self._get_email_body(message)
                }
                emails.append(email_info)
            
            logger.info(f"Retrieved {len(emails)} emails")
            return emails
        except Exception as e:
            logger.error(f"Error retrieving emails: {e}")
            return []
    
    def get_unread_emails(self) -> List[dict]:
        """Get unread emails"""
        try:
            if not self.imap_connection:
                logger.warning("Not connected to email server")
                return []
            
            self.imap_connection.select('INBOX')
            _, message_numbers = self.imap_connection.search(None, 'UNSEEN')
            
            emails = []
            message_ids = message_numbers[0].split()
            
            for message_id in message_ids:
                _, message_data = self.imap_connection.fetch(message_id, '(RFC822)')
                message = email.message_from_bytes(message_data[0][1])
                
                email_info = {
                    'from': message['From'],
                    'subject': self._decode_header(message['Subject']),
                    'date': message['Date'],
                    'body': self._get_email_body(message)
                }
                emails.append(email_info)
            
            logger.info(f"Retrieved {len(emails)} unread emails")
            return emails
        except Exception as e:
            logger.error(f"Error retrieving unread emails: {e}")
            return []
    
    def _decode_header(self, header: str) -> str:
        """Decode email header"""
        try:
            if not header:
                return ""
            
            decoded_header, encoding = decode_header(header)[0]
            if isinstance(decoded_header, bytes):
                return decoded_header.decode(encoding or 'utf-8')
            return decoded_header
        except Exception as e:
            logger.debug(f"Header decode failed: {e}")
            return str(header)
    
    def _get_email_body(self, message) -> str:
        """Extract email body"""
        try:
            if message.is_multipart():
                for part in message.get_payload():
                    if part.get_content_type() == 'text/plain':
                        return part.get_payload(decode=True).decode('utf-8', errors='ignore')
            else:
                return message.get_payload(decode=True).decode('utf-8', errors='ignore')
        except Exception as e:
            logger.debug(f"Failed to extract email body: {e}")
            # fall through to return a helpful message
        return "Unable to read email body"
    
    def search_emails(self, query: str) -> List[dict]:
        """Search emails"""
        try:
            if not self.imap_connection:
                logger.warning("Not connected to email server")
                return []
            
            self.imap_connection.select('INBOX')
            _, message_numbers = self.imap_connection.search(None, 'TEXT', query)
            
            emails = []
            message_ids = message_numbers[0].split()[:10]  # Limit to 10 results
            
            for message_id in message_ids:
                _, message_data = self.imap_connection.fetch(message_id, '(RFC822)')
                message = email.message_from_bytes(message_data[0][1])
                
                email_info = {
                    'from': message['From'],
                    'subject': self._decode_header(message['Subject']),
                    'date': message['Date'],
                    'body': self._get_email_body(message)
                }
                emails.append(email_info)
            
            logger.info(f"Found {len(emails)} emails matching '{query}'")
            return emails
        except Exception as e:
            logger.error(f"Error searching emails: {e}")
            return []
    
    def disconnect(self):
        """Disconnect from email server"""
        try:
            if self.imap_connection:
                self.imap_connection.close()
                self.imap_connection.logout()
                logger.info("Disconnected from email server")
        except Exception as e:
            logger.error(f"Error disconnecting: {e}")

# Global email reader instance
email_reader = EmailReader()
