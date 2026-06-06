import os
import sys
import logging
from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
from werkzeug.utils import secure_filename
from datetime import datetime
import numpy as np

# Add backend to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'backend'))

from config.config import config
from backend.ai_engine import ai_engine
from backend.security import security_manager
from backend.memory import memory
from backend.voice_processor import voice_processor
from backend.camera_manager import camera_manager
from backend.document_reader import document_reader
from backend.email_reader import email_reader
from backend.voice_cloner import voice_cloner
from backend.schedule_manager import schedule_manager

# Initialize Flask app
app = Flask(__name__)
CORS(app)

# Load configuration
env = os.getenv('FLASK_ENV', 'development')
app.config.from_object(config[env])

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# ==================== HEALTH & STATUS ====================

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.now().isoformat(),
        'version': '1.0.0'
    }), 200

@app.route('/api/status', methods=['GET'])
def status():
    """Get system status"""
    return jsonify({
        'ai_engine_running': ai_engine.is_running,
        'camera_available': camera_manager.is_initialized,
        'security_enabled': True,
        'timestamp': datetime.now().isoformat()
    }), 200

# ==================== INITIALIZATION ====================

@app.route('/api/init', methods=['POST'])
def initialize():
    """Initialize the AI system"""
    try:
        data = request.json or {}
        
        # Set user profile
        if 'name' in data:
            memory.set_user_profile(
                name=data['name'],
                age=data.get('age'),
                elderly_mode=data.get('elderly_mode', False)
            )
        
        # Start AI engine
        ai_engine.start()
        
        return jsonify({
            'message': 'VoiceAI initialized successfully',
            'timestamp': datetime.now().isoformat()
        }), 200
    except Exception as e:
        logger.error(f"Initialization error: {e}")
        return jsonify({'error': str(e)}), 500

# ==================== VOICE COMMANDS ====================

@app.route('/api/voice/command', methods=['POST'])
def voice_command():
    """Process voice command"""
    try:
        data = request.json or {}
        
        # Check for threats in input
        if 'text' in data:
            threats = security_manager.detect_threats(data['text'])
            if threats['detected']:
                return jsonify({'error': 'Suspicious input detected'}), 400
        
        # Process voice command
        response = ai_engine.process_voice_command(text_input=data.get('text'))
        
        return jsonify({
            'response': response,
            'timestamp': datetime.now().isoformat()
        }), 200
    except Exception as e:
        logger.error(f"Voice command error: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/voice/listen', methods=['POST'])
def listen_voice():
    """Listen and convert speech to text"""
    try:
        text = voice_processor.speech_to_text(use_microphone=True)
        
        if not text:
            return jsonify({'error': 'Could not understand audio'}), 400
        
        return jsonify({
            'text': text,
            'timestamp': datetime.now().isoformat()
        }), 200
    except Exception as e:
        logger.error(f"Voice listening error: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/voice/speak', methods=['POST'])
def speak():
    """Convert text to speech"""
    try:
        data = request.json or {}
        text = data.get('text', '')
        
        if not text:
            return jsonify({'error': 'No text provided'}), 400
        
        voice_processor.text_to_speech(text, speak_immediately=True)
        
        return jsonify({
            'message': 'Text spoken successfully',
            'timestamp': datetime.now().isoformat()
        }), 200
    except Exception as e:
        logger.error(f"Voice speak error: {e}")
        return jsonify({'error': str(e)}), 500

# ==================== CAMERA ====================

@app.route('/api/camera/status', methods=['GET'])
def camera_status():
    """Get camera status"""
    return jsonify(camera_manager.get_camera_status()), 200

@app.route('/api/camera/capture', methods=['POST'])
def camera_capture():
    """Capture and describe from camera"""
    try:
        frame = camera_manager.capture_frame()
        
        if frame is None:
            return jsonify({'error': 'Could not capture image'}), 400
        
        description = camera_manager.get_frame_description(frame)
        
        return jsonify({
            'description': description,
            'timestamp': datetime.now().isoformat()
        }), 200
    except Exception as e:
        logger.error(f"Camera error: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/camera/snapshot', methods=['POST'])
def camera_snapshot():
    """Save camera snapshot"""
    try:
        filename = camera_manager.save_snapshot()
        
        if not filename:
            return jsonify({'error': 'Could not save snapshot'}), 400
        
        return jsonify({
            'filename': filename,
            'timestamp': datetime.now().isoformat()
        }), 200
    except Exception as e:
        logger.error(f"Snapshot error: {e}")
        return jsonify({'error': str(e)}), 500

# ==================== EMAIL ====================

@app.route('/api/email/connect', methods=['POST'])
def email_connect():
    """Connect to email account"""
    try:
        data = request.json or {}
        email_address = data.get('email')
        password = data.get('password')
        
        if not email_address or not password:
            return jsonify({'error': 'Email and password required'}), 400
        
        # Encrypt password before storing
        encrypted_pass = security_manager.encrypt_data(password)
        memory.set_preference('email_password', encrypted_pass)
        memory.set_preference('email_address', email_address)
        
        success = email_reader.connect(email_address, password)
        
        if not success:
            return jsonify({'error': 'Could not connect to email'}), 400
        
        return jsonify({
            'message': 'Email connected successfully',
            'timestamp': datetime.now().isoformat()
        }), 200
    except Exception as e:
        logger.error(f"Email connection error: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/email/inbox', methods=['GET'])
def get_emails():
    """Get inbox emails"""
    try:
        limit = request.args.get('limit', 10, type=int)
        emails = email_reader.get_inbox_emails(limit=limit)
        
        return jsonify({
            'emails': emails,
            'count': len(emails),
            'timestamp': datetime.now().isoformat()
        }), 200
    except Exception as e:
        logger.error(f"Email retrieval error: {e}")
        return jsonify({'error': str(e)}), 500

# ==================== DOCUMENTS ====================

@app.route('/api/document/read', methods=['POST'])
def read_document():
    """Read a document"""
    try:
        data = request.json or {}
        file_path = data.get('file_path')
        
        if not file_path:
            # Check if file was uploaded
            if 'file' not in request.files:
                return jsonify({'error': 'No file provided'}), 400
            
            file = request.files['file']
            file_path = secure_filename(file.filename)
            os.makedirs('data/uploads', exist_ok=True)
            file.save(f'data/uploads/{file_path}')
            file_path = f'data/uploads/{file_path}'
        
        content = document_reader.read_document(file_path)
        
        if not content:
            return jsonify({'error': 'Could not read document'}), 400
        
        summary = document_reader.extract_summary(content)
        
        return jsonify({
            'content': content,
            'summary': summary,
            'length': len(content),
            'timestamp': datetime.now().isoformat()
        }), 200
    except Exception as e:
        logger.error(f"Document reading error: {e}")
        return jsonify({'error': str(e)}), 500

# ==================== VOICE CLONING ====================

@app.route('/api/voice/clone/store', methods=['POST'])
def store_voice_clone():
    """Store voice sample for cloning"""
    try:
        data = request.json or {}
        voice_name = data.get('voice_name', 'My Voice')
        
        # In production, would accept audio file
        # For now, expecting audio data
        
        return jsonify({
            'message': f'Voice clone "{voice_name}" saved',
            'timestamp': datetime.now().isoformat()
        }), 200
    except Exception as e:
        logger.error(f"Voice clone storage error: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/voice/clone/list', methods=['GET'])
def list_voices():
    """List saved voice profiles"""
    try:
        voices = voice_cloner.get_voice_list()
        
        return jsonify({
            'voices': voices,
            'count': len(voices),
            'timestamp': datetime.now().isoformat()
        }), 200
    except Exception as e:
        logger.error(f"Voice list error: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/voice/clone/set', methods=['POST'])
def set_active_voice():
    """Set active voice for synthesis"""
    try:
        data = request.json or {}
        voice_name = data.get('voice_name')
        
        if not voice_name:
            return jsonify({'error': 'Voice name required'}), 400
        
        success = voice_cloner.set_active_voice(voice_name)
        
        if not success:
            return jsonify({'error': f'Voice "{voice_name}" not found'}), 404
        
        return jsonify({
            'message': f'Active voice set to "{voice_name}"',
            'timestamp': datetime.now().isoformat()
        }), 200
    except Exception as e:
        logger.error(f"Voice setting error: {e}")
        return jsonify({'error': str(e)}), 500

# ==================== SCHEDULE & ALARMS ====================

@app.route('/api/alarm/add', methods=['POST'])
def add_alarm():
    """Add an alarm"""
    try:
        data = request.json or {}
        alarm_name = data.get('name')
        alarm_time = data.get('time')
        repeat_daily = data.get('repeat_daily', False)
        
        if not alarm_name or not alarm_time:
            return jsonify({'error': 'Name and time required'}), 400
        
        success = schedule_manager.add_alarm(alarm_name, alarm_time, repeat_daily=repeat_daily)
        
        if not success:
            return jsonify({'error': 'Could not add alarm'}), 400
        
        return jsonify({
            'message': f'Alarm "{alarm_name}" added',
            'timestamp': datetime.now().isoformat()
        }), 200
    except Exception as e:
        logger.error(f"Alarm add error: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/alarm/list', methods=['GET'])
def list_alarms():
    """List all alarms"""
    try:
        alarms = schedule_manager.get_alarms()
        
        return jsonify({
            'alarms': alarms,
            'count': len(alarms),
            'timestamp': datetime.now().isoformat()
        }), 200
    except Exception as e:
        logger.error(f"Alarm list error: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/schedule/add', methods=['POST'])
def add_schedule():
    """Add a scheduled event"""
    try:
        data = request.json or {}
        
        success = schedule_manager.add_event(
            event_name=data.get('name'),
            event_date=data.get('date'),
            event_time=data.get('time'),
            description=data.get('description')
        )
        
        if not success:
            return jsonify({'error': 'Could not add event'}), 400
        
        return jsonify({
            'message': 'Event added successfully',
            'timestamp': datetime.now().isoformat()
        }), 200
    except Exception as e:
        logger.error(f"Schedule add error: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/schedule/upcoming', methods=['GET'])
def upcoming_events():
    """Get upcoming events"""
    try:
        days = request.args.get('days', 7, type=int)
        events = schedule_manager.get_upcoming_events(days=days)
        
        return jsonify({
            'events': events,
            'count': len(events),
            'timestamp': datetime.now().isoformat()
        }), 200
    except Exception as e:
        logger.error(f"Upcoming events error: {e}")
        return jsonify({'error': str(e)}), 500

# ==================== MEMORY & PREFERENCES ====================

@app.route('/api/profile/set', methods=['POST'])
def set_profile():
    """Set user profile"""
    try:
        data = request.json or {}
        
        memory.set_user_profile(
            name=data.get('name'),
            age=data.get('age'),
            accessibility_needs=data.get('accessibility_needs'),
            preferred_theme=data.get('preferred_theme'),
            elderly_mode=data.get('elderly_mode', False)
        )
        
        return jsonify({
            'message': 'Profile updated successfully',
            'timestamp': datetime.now().isoformat()
        }), 200
    except Exception as e:
        logger.error(f"Profile setting error: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/profile/get', methods=['GET'])
def get_profile():
    """Get user profile"""
    try:
        profile = memory.get_user_profile()
        
        return jsonify({
            'profile': profile,
            'timestamp': datetime.now().isoformat()
        }), 200
    except Exception as e:
        logger.error(f"Profile retrieval error: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/memory/history', methods=['GET'])
def memory_history():
    """Get conversation history"""
    try:
        limit = request.args.get('limit', 50, type=int)
        days = request.args.get('days', 30, type=int)
        
        history = memory.get_conversation_history(limit=limit, days=days)
        
        return jsonify({
            'history': history,
            'count': len(history),
            'timestamp': datetime.now().isoformat()
        }), 200
    except Exception as e:
        logger.error(f"Memory history error: {e}")
        return jsonify({'error': str(e)}), 500

# ==================== SECURITY ====================

@app.route('/api/security/report', methods=['GET'])
def security_report():
    """Get security report"""
    try:
        report = security_manager.get_security_report()
        
        return jsonify(report), 200
    except Exception as e:
        logger.error(f"Security report error: {e}")
        return jsonify({'error': str(e)}), 500

# ==================== ERROR HANDLERS ====================

@app.errorhandler(404)
def not_found(error):
    return jsonify({'error': 'Endpoint not found'}), 404

@app.errorhandler(500)
def server_error(error):
    return jsonify({'error': 'Internal server error'}), 500

if __name__ == '__main__':
    port = int(os.getenv('APP_PORT', 5000))
    debug = os.getenv('FLASK_ENV') == 'development'
    
    logger.info(f"Starting VoiceAI Backend on port {port}")
    app.run(host='0.0.0.0', port=port, debug=debug)
