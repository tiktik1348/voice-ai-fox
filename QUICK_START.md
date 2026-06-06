# Quick Reference Guide 🦊

## Getting Started in 3 Steps

### Step 1: Install & Run
```bash
cd voice-ai-fox
./run.sh          # macOS/Linux
# or
run.bat           # Windows
```

### Step 2: Open Browser
```
http://localhost:8000
```

### Step 3: Click Microphone & Speak!
```
"Read my emails"
"What's the weather?"
"Set an alarm for 7 AM"
```

---

## Voice Commands

### General Commands
| Command | What It Does |
|---------|--------------|
| "Hello" | Greet the AI |
| "Help" | Show all commands |
| "Who are you?" | Learn about VoiceAI Fox |
| "Change theme" | Switch UI theme |
| "Settings" | Open settings dialog |

### Email Commands
| Command | What It Does |
|---------|--------------|
| "Read my emails" | Show recent emails |
| "Check unread emails" | Get unread messages |
| "Search for [text]" | Find emails containing text |
| "Connect my email" | Set up email account |

### Document Commands
| Command | What It Does |
|---------|--------------|
| "Read document" | Upload and read file |
| "Summarize [file]" | Get document summary |
| "Search in document" | Find text in document |

### Camera Commands
| Command | What It Does |
|---------|--------------|
| "What do you see?" | Describe camera view |
| "Take a picture" | Capture snapshot |
| "Detect faces" | Find people in camera |
| "Check motion" | Detect movement |

### Schedule Commands
| Command | What It Does |
|---------|--------------|
| "Set alarm for 7 AM" | Create one-time alarm |
| "Daily reminder at 9 PM" | Create daily alarm |
| "Show my schedule" | List upcoming events |
| "Add event tomorrow" | Create calendar event |

### Voice Commands
| Command | What It Does |
|---------|--------------|
| "Record my voice" | Create voice clone |
| "Change your voice" | Use different voice |
| "List my voices" | Show saved voices |
| "Use slower speech" | Activate elderly mode |

### Search Commands
| Command | What It Does |
|---------|--------------|
| "Search for [topic]" | Search Wikipedia |
| "Tell me about [topic]" | Answer question |
| "Look up [information]" | Find on web |

---

## Keyboard Shortcuts

| Key | Action |
|-----|--------|
| `Enter` | Send text command |
| `Ctrl + K` | Focus microphone |
| `Ctrl + S` | Open settings |
| `Ctrl + T` | Toggle theme |
| `Esc` | Close modal |
| `Tab` | Navigate UI |

---

## Settings

### User Profile
- **Name**: Your name
- **Age**: For personalized responses
- **Elderly Mode**: Slower, simpler speech

### Voice
- **Speed**: 0.5x to 2.0x
- **Volume**: 0-100%
- **Gender**: Male or Female

### Theme
- Dark Mode (default)
- Light Mode
- Forest Green
- Ocean Blue
- Sunset Orange
- Midnight Purple

### Email Setup
```
1. Click Settings ⚙️
2. Enter email address
3. Enter app password (for Gmail)
4. Click "Connect Email"
```

---

## Common Questions

### Q: Microphone not working?
**A:** 
1. Check browser permissions (🔒 icon)
2. Ensure microphone is connected
3. Try refreshing page

### Q: Camera shows black screen?
**A:**
1. Grant camera permission
2. Check camera is working
3. Try different browser

### Q: Email won't connect?
**A:**
1. Use Gmail app password, not password
2. Enable IMAP in Gmail settings
3. Check username is correct

### Q: How do I enable Elderly Mode?
**A:**
1. Open Settings ⚙️
2. Check "Enable Elderly Mode"
3. Speech will be slower

### Q: Can I use without internet?
**A:** Some features work offline (voice recording, documents). Others need connection (emails, web search).

---

## Tips & Tricks

### Maximize Privacy
- ✅ All data stored locally
- ✅ Use app passwords (not real passwords)
- ✅ Review security report regularly

### Get Better Accuracy
- 🎤 Speak clearly
- 📍 Be in quiet room
- 🗣️ Use complete sentences
- 🌐 Check your language setting

### Quick Features Access
- 📧 Click "Emails" button
- 📷 Click "Camera" button
- 📄 Click "Documents" button
- 📅 Click "Schedule" button
- 🎵 Click "Voice" button

### Custom Voice Setup
1. Go to Voice 🎵
2. Click "Start Recording"
3. Speak naturally for 10 seconds
4. Name your voice
5. Use in responses

### Save Documents
1. Click "Documents" 📄
2. Select file
3. AI reads and summarizes
4. Set reminders about content

---

## Troubleshooting Checklist

- [ ] Backend is running (`python backend/app.py`)
- [ ] Frontend is served (`python -m http.server 8000`)
- [ ] Browser is updated (latest Chrome/Firefox)
- [ ] Microphone is enabled in browser
- [ ] Volume is not muted
- [ ] Internet connection is stable
- [ ] Port 5000 is available
- [ ] No firewall blocking

---

## Performance Tips

1. **Close unused tabs** - Save memory
2. **Clear cache monthly** - Better performance
3. **Update browser** - Latest security
4. **Check logs** - `data/logs/app.log`
5. **Backup data** - `cp data/memory.db data/memory.db.backup`

---

## Security Best Practices

- 🔒 Use strong passwords
- 🔒 Enable 2FA on email
- 🔒 Never share API keys
- 🔒 Review settings regularly
- 🔒 Update application regularly
- 🔒 Check security report
- 🔒 Use HTTPS in production

---

## Development Commands

```bash
# View logs
tail -f data/logs/app.log

# Backup database
cp data/memory.db data/memory.db.backup

# Clear cache
rm -rf data/__pycache__

# Check API health
curl http://localhost:5000/api/health

# Test voice
python -c "from backend.voice_processor import voice_processor; voice_processor.text_to_speech('Hello')"
```

---

## API Endpoints Quick Reference

```
Voice:
  POST /api/voice/command
  POST /api/voice/listen
  POST /api/voice/speak

Email:
  POST /api/email/connect
  GET  /api/email/inbox

Camera:
  POST /api/camera/capture
  POST /api/camera/snapshot

Documents:
  POST /api/document/read

Schedule:
  POST /api/alarm/add
  GET  /api/alarm/list
  POST /api/schedule/add
  GET  /api/schedule/upcoming

Profile:
  POST /api/profile/set
  GET  /api/profile/get
```

---

## Recommended Settings

### For Office Use
- Theme: Ocean Blue
- Speed: 1.0x
- Volume: 70%

### For Home Use
- Theme: Dark Mode
- Speed: Normal
- Volume: 80%

### For Elderly Users
- Theme: Light Mode
- Enable Elderly Mode
- Speed: 0.7x
- Volume: 100%

### For Accessibility
- Theme: High Contrast
- Camera Descriptions: On
- Keyboard Navigation: On

---

## Feature Roadmap

**Currently Available** ✅
- Voice input/output
- Document reading
- Email management
- Camera vision
- Voice cloning
- Scheduling
- Long-term memory
- Elderly mode
- 6 themes
- Security features

**Coming Soon** 🚀
- Google Calendar integration
- Real-time translation
- Sentiment analysis
- Mobile apps
- Cloud synchronization

---

## Need Help?

1. **Read Documentation**
   - README.md - Overview
   - SETUP.md - Installation
   - FEATURES.md - All features

2. **Check Logs**
   - `data/logs/app.log`

3. **Review Settings**
   - Open Settings ⚙️
   - Check configuration

4. **Test Manually**
   - Use text input instead of voice
   - Try specific endpoints
   - Check browser console

5. **GitHub Issues**
   - Search existing issues
   - Create new issue with details

---

## Fun Commands to Try! 🎉

```
"Tell me a joke"
"What's your favorite color?"
"Can you be more sarcastic?"
"Do you dream?"
"Are you intelligent?"
"What's the meaning of life?"
"Sing a song"
"Quote Shakespeare"
"Tell me about yourself"
```

---

## Remember! 🦊

- **VoiceAI Fox is your friend** - Treat it kindly!
- **Privacy first** - Your data stays local
- **Have fun** - Enjoy the sarcasm
- **Explore features** - There's lots to discover
- **Provide feedback** - Help make it better

---

**🦊 Friendly. Sarcastic. Helpful. Human.**

Made with ❤️ for you.
