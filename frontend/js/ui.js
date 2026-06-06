// UI Management Functions

class UIManager {
    constructor() {
        this.currentTheme = 'dark-theme';
        this.modals = {};
        this.init();
    }

    init() {
        this.cacheElements();
        this.setupEventListeners();
        this.loadTheme();
    }

    cacheElements() {
        // Panels
        this.welcomePanel = document.getElementById('welcome-panel');
        this.mainInterface = document.getElementById('main-interface');

        // Buttons
        this.startBtn = document.getElementById('start-btn');
        this.helpBtn = document.getElementById('help-btn');
        this.listenBtn = document.getElementById('listen-btn');
        this.sendBtn = document.getElementById('send-btn');
        this.themeToggle = document.getElementById('theme-toggle');
        this.settingsBtn = document.getElementById('settings-btn');

        // Input elements
        this.textInput = document.getElementById('text-input');

        // Response container
        this.responseContainer = document.getElementById('response-container');

        // Action buttons
        this.emailBtn = document.getElementById('email-btn');
        this.cameraBtn = document.getElementById('camera-btn');
        this.documentsBtn = document.getElementById('documents-btn');
        this.scheduleBtn = document.getElementById('schedule-btn');
        this.alarmsBtn = document.getElementById('alarms-btn');
        this.voiceBtn = document.getElementById('voice-btn');

        // Modals
        this.settingsModal = document.getElementById('settings-modal');
        this.emailModal = document.getElementById('email-modal');
        this.cameraModal = document.getElementById('camera-modal');
        this.voiceModal = document.getElementById('voice-modal');
        this.scheduleModal = document.getElementById('schedule-modal');
    }

    setupEventListeners() {
        // Welcome panel
        this.startBtn.addEventListener('click', () => this.startApp());
        this.helpBtn.addEventListener('click', () => this.showHelp());

        // Voice controls
        this.listenBtn.addEventListener('click', () => this.toggleListening());
        this.sendBtn.addEventListener('click', () => this.sendText());
        this.textInput.addEventListener('keypress', (e) => {
            if (e.key === 'Enter') this.sendText();
        });

        // Theme and settings
        this.themeToggle.addEventListener('click', () => this.toggleTheme());
        this.settingsBtn.addEventListener('click', () => this.openModal('settings'));

        // Action buttons
        this.emailBtn.addEventListener('click', () => this.openModal('email'));
        this.cameraBtn.addEventListener('click', () => this.openModal('camera'));
        this.documentsBtn.addEventListener('click', () => this.showDocumentUpload());
        this.scheduleBtn.addEventListener('click', () => this.openModal('schedule'));
        this.alarmsBtn.addEventListener('click', () => this.openModal('schedule'));
        this.voiceBtn.addEventListener('click', () => this.openModal('voice'));

        // Modal close buttons
        document.querySelectorAll('.close-btn').forEach(btn => {
            btn.addEventListener('click', (e) => {
                e.target.closest('.modal').style.display = 'none';
            });
        });

        // Settings modal buttons
        document.getElementById('close-settings').addEventListener('click', () => {
            this.settingsModal.style.display = 'none';
        });
        document.getElementById('save-settings').addEventListener('click', () => {
            this.saveSettings();
        });

        // Settings modal range inputs
        document.getElementById('voice-speed').addEventListener('input', (e) => {
            document.getElementById('speed-value').textContent = e.target.value + 'x';
        });
        document.getElementById('voice-volume').addEventListener('input', (e) => {
            document.getElementById('volume-value').textContent = e.target.value + '%';
        });

        // Alarm controls
        document.getElementById('add-alarm-btn').addEventListener('click', () => {
            this.addAlarm();
        });

        // Voice recording
        document.getElementById('record-voice-btn').addEventListener('click', () => {
            this.startVoiceRecording();
        });

        // Camera capture
        document.getElementById('capture-btn').addEventListener('click', () => {
            this.captureSnapshot();
        });

        // Email connect
        document.getElementById('email-connect-btn').addEventListener('click', () => {
            this.connectEmail();
        });
    }

    startApp() {
        this.welcomePanel.style.display = 'none';
        this.mainInterface.style.display = 'block';
        this.addSystemMessage('VoiceAI Fox is ready! How can I help you?');
    }

    showHelp() {
        const helpText = `
        VoiceAI Fox Features:
        📧 Emails - Read and manage your emails
        📷 Camera - See what's around you
        📄 Documents - Read PDFs and documents
        📅 Schedule - Manage your calendar and events
        ⏰ Alarms - Set reminders and alarms
        🎵 Voice - Create custom voice profiles
        
        Commands:
        - Click the microphone to give voice commands
        - Type commands and press Enter
        - Use settings to customize your experience
        `;
        alert(helpText);
    }

    toggleListening() {
        this.listenBtn.classList.toggle('recording');
        // Voice functionality will be handled in voice.js
    }

    async sendText() {
        const text = this.textInput.value.trim();
        if (!text) return;

        // Add user message
        this.addUserMessage(text);

        try {
            const response = await api.processVoiceCommand(text);
            this.addAIMessage(response.response);
            this.textInput.value = '';
        } catch (error) {
            this.addErrorMessage('Sorry, I encountered an error. Please try again.');
        }
    }

    addUserMessage(text) {
        const messageEl = document.createElement('div');
        messageEl.className = 'response-message response-user';
        messageEl.textContent = text;
        this.responseContainer.appendChild(messageEl);
        this.responseContainer.scrollTop = this.responseContainer.scrollHeight;
    }

    addAIMessage(text) {
        const messageEl = document.createElement('div');
        messageEl.className = 'response-message response-ai';
        messageEl.textContent = text;
        this.responseContainer.appendChild(messageEl);
        this.responseContainer.scrollTop = this.responseContainer.scrollHeight;
    }

    addSystemMessage(text) {
        const messageEl = document.createElement('div');
        messageEl.className = 'response-message response-ai';
        messageEl.textContent = text;
        this.responseContainer.appendChild(messageEl);
    }

    addErrorMessage(text) {
        const messageEl = document.createElement('div');
        messageEl.className = 'response-message response-ai';
        messageEl.style.borderLeftColor = '#D62828';
        messageEl.textContent = '❌ ' + text;
        this.responseContainer.appendChild(messageEl);
    }

    toggleTheme() {
        const themes = ['dark-theme', 'light-theme', 'forest-theme', 'ocean-theme', 'sunset-theme', 'midnight-theme'];
        const appContainer = document.getElementById('app');
        
        const currentIndex = themes.indexOf(this.currentTheme);
        const nextIndex = (currentIndex + 1) % themes.length;
        
        this.currentTheme = themes[nextIndex];
        appContainer.className = `app-container ${this.currentTheme}`;
        localStorage.setItem('theme', this.currentTheme);
    }

    loadTheme() {
        const savedTheme = localStorage.getItem('theme') || 'dark-theme';
        this.currentTheme = savedTheme;
        document.getElementById('app').className = `app-container ${savedTheme}`;
    }

    saveSettings() {
        const profile = {
            name: document.getElementById('profile-name').value,
            age: parseInt(document.getElementById('profile-age').value) || null,
            elderly_mode: document.getElementById('elderly-mode').checked,
            preferred_theme: document.getElementById('theme-select').value,
        };

        api.setProfile(profile).then(() => {
            this.addSystemMessage('Settings saved successfully!');
            this.settingsModal.style.display = 'none';
        }).catch(err => {
            this.addErrorMessage('Failed to save settings');
        });
    }

    openModal(modalName) {
        const modal = document.getElementById(`${modalName}-modal`);
        if (modal) {
            modal.style.display = 'flex';
            
            // Load modal content
            if (modalName === 'email') this.loadEmails();
            if (modalName === 'schedule') this.loadSchedule();
            if (modalName === 'voice') this.loadVoices();
            if (modalName === 'camera') this.loadCamera();
        }
    }

    async loadEmails() {
        const emailList = document.getElementById('email-list');
        emailList.innerHTML = '<p>Loading emails...</p>';

        try {
            const response = await api.getEmails();
            emailList.innerHTML = '';

            response.emails.forEach(email => {
                const emailEl = document.createElement('div');
                emailEl.className = 'list-item';
                emailEl.innerHTML = `
                    <h4>From: ${email.from}</h4>
                    <h5>${email.subject}</h5>
                    <p>${email.body.substring(0, 100)}...</p>
                    <p style="font-size: 0.85rem; color: var(--text-secondary);">${email.date}</p>
                `;
                emailList.appendChild(emailEl);
            });
        } catch (error) {
            emailList.innerHTML = '<p>Failed to load emails. Make sure to connect your email in settings.</p>';
        }
    }

    async loadSchedule() {
        try {
            const alarmsResponse = await api.listAlarms();
            const eventsResponse = await api.getUpcomingEvents();

            // Load alarms
            const alarmsList = document.getElementById('alarms-list');
            alarmsList.innerHTML = '';
            alarmsResponse.alarms.forEach(alarm => {
                const alarmEl = document.createElement('div');
                alarmEl.className = 'list-item';
                alarmEl.innerHTML = `
                    <h4>${alarm.name}</h4>
                    <p>Time: ${alarm.time}</p>
                    <p>${alarm.repeat_daily ? '🔄 Daily' : '⏰ Once'}</p>
                `;
                alarmsList.appendChild(alarmEl);
            });

            // Load events
            const eventsList = document.getElementById('events-list');
            eventsList.innerHTML = '';
            eventsResponse.events.forEach(event => {
                const eventEl = document.createElement('div');
                eventEl.className = 'list-item';
                eventEl.innerHTML = `
                    <h4>${event.name}</h4>
                    <p>Date: ${event.date}</p>
                    ${event.time ? `<p>Time: ${event.time}</p>` : ''}
                `;
                eventsList.appendChild(eventEl);
            });
        } catch (error) {
            this.addErrorMessage('Failed to load schedule');
        }
    }

    async loadVoices() {
        try {
            const response = await api.listVoices();
            const voiceList = document.getElementById('voice-list');
            voiceList.innerHTML = '';

            if (response.voices.length === 0) {
                voiceList.innerHTML = '<p>No voice profiles yet. Record one to get started!</p>';
            } else {
                response.voices.forEach(voice => {
                    const voiceEl = document.createElement('div');
                    voiceEl.className = 'list-item';
                    voiceEl.innerHTML = `
                        <h4>${voice.name}</h4>
                        <p>Pitch: ${voice.pitch.toFixed(0)} Hz</p>
                        <p>Duration: ${voice.duration.toFixed(0)}s</p>
                        <button class="btn btn-primary" onclick="ui.setActiveVoice('${voice.name}')">Use This Voice</button>
                    `;
                    voiceList.appendChild(voiceEl);
                });
            }
        } catch (error) {
            this.addErrorMessage('Failed to load voices');
        }
    }

    async loadCamera() {
        try {
            const response = await api.captureFromCamera();
            document.getElementById('camera-description').textContent = response.description;
        } catch (error) {
            document.getElementById('camera-description').textContent = 'Unable to access camera. Please check permissions.';
        }
    }

    async addAlarm() {
        const name = document.getElementById('alarm-name').value;
        const time = document.getElementById('alarm-time').value;
        const repeat = document.getElementById('alarm-repeat').checked;

        if (!name || !time) {
            alert('Please fill in all fields');
            return;
        }

        try {
            await api.addAlarm(name, time, repeat);
            this.addSystemMessage(`Alarm "${name}" set for ${time}`);
            document.getElementById('alarm-name').value = '';
            document.getElementById('alarm-time').value = '';
            document.getElementById('alarm-repeat').checked = false;
            this.loadSchedule();
        } catch (error) {
            this.addErrorMessage('Failed to set alarm');
        }
    }

    startVoiceRecording() {
        // Voice recording will be handled in voice.js
        alert('Voice recording feature coming soon!');
    }

    async captureSnapshot() {
        try {
            const response = await api.getCameraSnapshot();
            this.addSystemMessage(`Snapshot saved: ${response.filename}`);
        } catch (error) {
            this.addErrorMessage('Failed to capture snapshot');
        }
    }

    async connectEmail() {
        const email = document.getElementById('email-input').value;
        const password = prompt('Enter your email password:');

        if (!email || !password) return;

        try {
            await api.connectEmail(email, password);
            this.addSystemMessage('Email connected successfully!');
            this.loadEmails();
        } catch (error) {
            this.addErrorMessage('Failed to connect email. Check your credentials.');
        }
    }

    showDocumentUpload() {
        const input = document.createElement('input');
        input.type = 'file';
        input.accept = '.pdf,.docx,.txt,.doc,.md';
        input.addEventListener('change', async (e) => {
            if (!e.target.files[0]) return;

            try {
                const response = await api.uploadAndReadDocument(e.target.files[0]);
                this.addSystemMessage(`Document loaded: ${e.target.files[0].name}`);
                this.addAIMessage(`Summary: ${response.summary}`);
            } catch (error) {
                this.addErrorMessage('Failed to read document');
            }
        });
        input.click();
    }

    async setActiveVoice(voiceName) {
        try {
            await api.setActiveVoice(voiceName);
            this.addSystemMessage(`Voice changed to "${voiceName}"`);
        } catch (error) {
            this.addErrorMessage('Failed to change voice');
        }
    }
}

// Initialize UI Manager
const ui = new UIManager();
