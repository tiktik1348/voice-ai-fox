# VoiceAI Fox 🦊

## Your Intelligent, Friendly, Sarcastic Voice Assistant

VoiceAI Fox is a comprehensive open-source voice AI assistant designed to help users with voice commands, document reading, email management, camera vision, and much more. It's built with a friendly, sarcastic personality and includes special features for accessibility.

### ✨ Features

#### Core Features
- **Voice Commands**: Natural language voice input and processing
- **Text-to-Speech**: Convert responses to natural-sounding audio
- **Document Reading**: Read PDFs, DOCX, TXT, and other document formats
- **Email Management**: Connect to your email and read messages
- **Camera Vision**: See and describe what the camera sees (great for blind users)
- **Web Search**: Search trusted sources like Wikipedia and Google

#### Advanced Features
- **Voice Cloning**: Record a 10-second voice sample and the AI will use your voice
- **Smart Scheduling**: Set alarms, reminders, and manage your calendar
- **Long-term Memory**: Remembers your preferences, schedule, and conversation history
- **Elderly Assistance Mode**: Slower speech, simplified commands, detailed guidance for seniors
- **Multiple Themes**: Dark, Light, Forest Green, Ocean Blue, Sunset Orange, Midnight Purple
- **Accessibility Features**: High contrast mode, text-to-speech, sarcastic & human tone

#### Security Features
- **End-to-End Encryption**: Sensitive data is encrypted
- **Threat Detection**: Identifies and blocks malicious inputs
- **Rate Limiting**: Prevents brute force attacks
- **Secure Password Storage**: PBKDF2 hashing with salt
- **HTTPS Ready**: Can be configured for production use

### 🚀 Quick Start

#### Prerequisites
- Python 3.8+
- Node.js (for frontend development)
- Microphone and camera (recommended)
- Google Cloud credentials (optional, for some features)

#### Installation

1. **Clone the repository**
```bash
git clone https://github.com/yourusername/voice-ai-fox.git
cd voice-ai-fox
```

2. **Set up Python environment**
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Configure environment**
```bash
cp .env.example .env
# Edit .env with your configuration
```

5. **Initialize database**
```bash
python backend/app.py
```

6. **Start the backend server**
```bash
python backend/app.py
```

The API will be available at `http://localhost:5000`

7. **Open the frontend**
Open `frontend/index.html` in your web browser, or serve it with:
```bash
python -m http.server 8000
```

Then visit `http://localhost:8000`

### ✅ Run tests

```bash
python -m unittest discover tests
```

### 📋 Configuration

Edit `.env` file to customize:

```env
# Voice Settings
VOICE_GENDER=female
VOICE_ACCENT=en-US

# Camera
CAMERA_ENABLED=True
CAMERA_INDEX=0

# Email
IMAP_SERVER=imap.gmail.com
IMAP_PORT=993

# Elderly Mode
ELDERLY_MODE_ENABLED=True
SPEECH_SPEED=0.8

# Security
ENABLE_ENCRYPTION=True
MAX_FILE_SIZE=52428800
```

### 🎤 Usage

#### Voice Commands
1. Click the microphone button
2. Speak your command clearly
3. The AI will respond with voice or text

#### Example Commands
- "Read my emails"
- "What can you see from the camera?"
- "Set an alarm for 7 AM"
- "Search for information about Python"
- "Change your voice to sound like me"
- "Enable elderly mode"

#### Document Reading
- Use the Documents button
- Upload PDF, DOCX, or TXT files
- The AI will read and summarize them

#### Voice Cloning
1. Go to Voice Settings
2. Click "Record Your Voice"
3. Speak for 10 seconds
4. The AI will use your voice for future responses

#### Email Setup
1. Go to Settings
2. Enter your email and password
3. The AI will connect and read your emails

### 🏗️ Architecture

```
voice-ai-fox/
├── backend/
│   ├── app.py                 # Flask API server
│   ├── ai_engine.py          # Main AI logic
│   ├── voice_processor.py    # Speech recognition & synthesis
│   ├── camera_manager.py     # Camera and vision
│   ├── document_reader.py    # Document parsing
│   ├── email_reader.py       # Email integration
│   ├── voice_cloner.py       # Voice customization
│   ├── schedule_manager.py   # Alarms and scheduling
│   ├── memory.py             # Long-term memory
│   ├── security.py           # Security features
│   └── requirements-backend.txt
├── frontend/
│   ├── index.html            # Main UI
│   ├── css/
│   │   ├── style.css         # Main styles
│   │   └── themes.css        # Theme variations
│   └── js/
│       ├── api.js            # API client
│       ├── ui.js             # UI management
│       ├── voice.js          # Voice controls
│       └── main.js           # App initialization
├── config/
│   └── config.py             # Configuration management
├── data/
│   ├── memory.db             # User data
│   └── logs/                 # Application logs
└── README.md
```

### 🔐 Security

VoiceAI Fox includes multiple security layers:

1. **Input Validation**: Detects SQL injection, command injection, path traversal
2. **Encryption**: Fernet symmetric encryption for sensitive data
3. **Password Security**: PBKDF2 with 100,000 iterations
4. **Rate Limiting**: Prevents brute force attacks
5. **HTTPS**: Ready for production deployment
6. **Error Handling**: Doesn't expose internal details

### 🎨 Themes

Available themes:
- **Dark Mode** (Default) - Easy on the eyes
- **Light Mode** - Classic bright interface
- **Forest Green** - Nature-inspired
- **Ocean Blue** - Calming blue tones
- **Sunset Orange** - Warm and inviting
- **Midnight Purple** - Modern and sleek

Switch themes by clicking the 🌓 button in the header.

### ♿ Accessibility Features

- **Elderly Mode**: Slower speech, larger text, simplified commands
- **High Contrast Mode**: Better visibility for visually impaired
- **Keyboard Navigation**: Full keyboard support
- **Screen Reader Compatible**: Works with screen readers
- **Camera Description**: AI describes what it sees for blind users

### 🧠 Long-term Memory

The AI remembers:
- Your preferences and settings
- Your schedule and important dates
- Conversation history
- Learned patterns about your habits
- Custom voice profiles

Data is encrypted and stored locally by default.

### 📱 Mobile Support

VoiceAI Fox works on mobile browsers with voice input via the Web Speech API.

### 🐛 Troubleshooting

**Microphone not working**
- Check browser permissions
- Ensure microphone is connected
- Try different browser

**Backend connection fails**
- Ensure Flask server is running: `python backend/app.py`
- Check if port 5000 is available
- Look at backend logs

**Email not connecting**
- Enable 2-factor authentication app passwords
- Check IMAP is enabled in email settings
- Verify username and password

**Camera not found**
- Check camera is connected and working
- Grant browser camera permissions
- Try restarting the application

### 📝 Contributing

Contributions are welcome! Please:
1. Fork the repository
2. Create a feature branch
3. Submit a pull request

### 📄 License

This project is open source and available under the MIT License.

### ⚖️ Legal Notice

- Use responsibly and ethically
- Respect user privacy
- Don't use for unauthorized surveillance
- Comply with local regulations

### 🙏 Acknowledgments

- Built with Python, Flask, and Web Speech API
- Uses open-source libraries for document processing
- Icons from Emoji
- Inspired by modern voice assistants

### 📞 Support

For issues, questions, or suggestions:
- Open an issue on GitHub
- Check existing issues for solutions
- Read the documentation

### 🚀 Future Features

- Offline support with Service Workers
- Multi-language support
- Advanced NLP for better understanding
- Integration with smart home devices
- Mobile app version
- Advanced voice synthesis with TensorFlow
- Real-time language translation
- Emotion detection in voice

---

**Made with ❤️ by VoiceAI Fox Team**

🦊 Friendly. Sarcastic. Helpful. Human.
