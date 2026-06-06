# VoiceAI Fox Setup Guide 🦊

A step-by-step guide to set up and run VoiceAI Fox on your system.

## System Requirements

- **OS**: Windows, macOS, or Linux
- **Python**: 3.8 or higher
- **RAM**: 4GB minimum (8GB recommended)
- **Disk Space**: 2GB
- **Hardware**: Microphone, speakers, camera (optional)
- **Optional Linux dependency**: `espeak` / `libespeak1` for local text-to-speech audio

## Step-by-Step Installation

### 1. Clone the Repository

```bash
git clone https://github.com/yourusername/voice-ai-fox.git
cd voice-ai-fox
```

### 2. Create Virtual Environment

**Windows:**
```bash
python -m venv venv
venv\Scripts\activate
```

**macOS/Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

**If you encounter issues:**
```bash
# Install system dependencies (Ubuntu/Debian)
sudo apt-get install python3-dev portaudio19-dev

# macOS (with Homebrew)
brew install portaudio
```

### 4. Configure Environment

```bash
cp .env.example .env
```

Edit `.env` and set your preferences:
```env
FLASK_ENV=development
FLASK_DEBUG=True
APP_PORT=5000
SECRET_KEY=your-secure-key-here
GOOGLE_CLOUD_PROJECT=your-project-id
```

### 5. Database Setup

```bash
mkdir -p data/logs
```

The database will be created automatically on first run.

### 6. Start Backend Server

```bash
python backend/app.py
```

You should see:
```
Starting VoiceAI Backend on port 5000
Running on http://0.0.0.0:5000
```

### 7. Serve Frontend (in a new terminal)

**Using Python's built-in server:**
```bash
cd frontend
python -m http.server 8000
```

**Or use Node.js:**
```bash
cd frontend
python -m SimpleHTTPServer
```

### 8. Open in Browser

Visit: `http://localhost:8000`

## Initial Setup

### First Time Use

1. **Set Up Profile**
   - Click ⚙️ Settings in the header
   - Enter your name and age
   - Choose your theme
   - Save settings

2. **Enable Elderly Mode (Optional)**
   - Check "Enable Elderly Mode" if desired
   - Speech will be slower and clearer

3. **Connect Email (Optional)**
   - Go to Settings → Email Configuration
   - Enter your email and app password
   - Click "Connect Email"

   **Note**: For Gmail:
   - Enable 2-Factor Authentication
   - Generate an [App Password](https://myaccount.google.com/apppasswords)
   - Use the app password (not your regular password)

### Voice Customization

1. Click 🎵 Voice button
2. Click "Start Recording"
3. Speak naturally for 10 seconds
4. Save your voice profile
5. Use it for future responses

## Configuration Options

### Voice Settings

```env
VOICE_GENDER=female          # or male
VOICE_ACCENT=en-US
RESPONSE_TIMEOUT=30          # seconds
```

### Camera Settings

```env
CAMERA_ENABLED=True
CAMERA_INDEX=0               # 0 for default, 1 for secondary, etc.
```

### Security Settings

```env
ENABLE_ENCRYPTION=True
MAX_FILE_SIZE=52428800       # 50MB
HASHING_ALGORITHM=sha256
```

### Elderly Mode

```env
ELDERLY_MODE_ENABLED=True
SPEECH_SPEED=0.8             # 0.5 to 2.0
```

## Troubleshooting

### Microphone Issues

**Problem**: Microphone not recognized
```bash
# List available audio devices
python -c "import pyaudio; p = pyaudio.PyAudio(); [print(i, p.get_device_info_by_index(i)['name']) for i in range(p.get_device_count())]"
```

**Solution**: Update CAMERA_INDEX or AUDIO_DEVICE_INDEX in .env

### Port Already in Use

**Problem**: Port 5000 is already in use
```bash
# Find and kill process
lsof -i :5000  # macOS/Linux
netstat -ano | findstr :5000  # Windows

# Change port in .env
APP_PORT=5001
```

### Email Connection Issues

**Problem**: Cannot connect to Gmail
- Enable "Less secure app access"
- Or use an [App Password](https://myaccount.google.com/apppasswords)
- Check IMAP is enabled in Gmail settings

### Camera Permission Denied

**Browser Permission**:
- Click the camera icon in the address bar
- Select "Allow"

**System Permission** (macOS):
```bash
# Grant camera access
System Preferences → Security & Privacy → Camera
```

### Dependencies Installation Error

```bash
# Try installing individual packages
pip install --no-cache-dir -r requirements.txt

# Or upgrade setuptools
pip install --upgrade setuptools wheel
```

## Production Deployment

### Using Gunicorn

```bash
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 backend.app:app
```

### Using Docker

```dockerfile
FROM python:3.10-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["python", "backend/app.py"]
```

```bash
docker build -t voice-ai-fox .
docker run -p 5000:5000 -p 8000:8000 voice-ai-fox
```

### SSL/HTTPS Setup

1. Install certbot:
```bash
pip install certbot
```

2. Generate certificate:
```bash
certbot certonly --standalone -d yourdomain.com
```

3. Update Flask configuration:
```python
ssl_context=('path/to/cert.pem', 'path/to/key.pem')
```

## Testing

```bash
# Run unit tests
python -m unittest discover tests
```

## Performance Tips

1. **Reduce Response Timeout**: Lower in .env for faster responses
2. **Enable Caching**: Uncomment caching in config.py
3. **Use Hardware Acceleration**: Enable GPU support for speech synthesis
4. **Database Optimization**: Run `VACUUM` on SQLite periodically

## Database Maintenance

```bash
# Backup database
cp data/memory.db data/memory.db.backup

# Clean old data
python -c "from backend.memory import memory; memory.cleanup_old_data(days=90)"
```

## Logging

View logs:
```bash
tail -f data/logs/app.log
```

Adjust log level in config.py:
```python
LOG_LEVEL=DEBUG  # or INFO, WARNING, ERROR
```

## Uninstall

```bash
# Deactivate virtual environment
deactivate

# Remove virtual environment
rm -rf venv  # macOS/Linux
rmdir venv   # Windows
```

## Getting Help

- Check the [README.md](README.md)
- Review [GitHub Issues](https://github.com/yourusername/voice-ai-fox/issues)
- Create a new issue with:
  - Your OS and Python version
  - Error messages
  - Steps to reproduce

## Advanced Configuration

### Custom TTS Voice

Edit `backend/voice_processor.py`:
```python
def _setup_tts_engine(self):
    voices = self.tts_engine.getProperty('voices')
    # Choose specific voice index
    self.tts_engine.setProperty('voice', voices[2].id)
```

### Custom Email Server

Edit `.env`:
```env
IMAP_SERVER=imap.yourdomain.com
IMAP_PORT=993
SMTP_SERVER=smtp.yourdomain.com
SMTP_PORT=587
```

### Language Support

In `.env`:
```env
VOICE_ACCENT=es-ES  # Spanish
VOICE_ACCENT=fr-FR  # French
VOICE_ACCENT=de-DE  # German
```

## Next Steps

1. ✅ Complete setup
2. 📖 Read the [README.md](README.md)
3. 🎤 Try voice commands
4. 📧 Connect your email
5. 🎵 Create voice profiles
6. 📚 Read documents
7. 🧠 Set up your schedule
8. 🌐 Explore all features

---

**Happy Voice Assistant-ing!** 🦊
