// API Configuration and Functions
const API_BASE_URL = 'http://localhost:5000/api';

class VoiceAIAPI {
    constructor(baseURL = API_BASE_URL) {
        this.baseURL = baseURL;
    }

    async request(endpoint, options = {}) {
        const url = `${this.baseURL}${endpoint}`;
        const defaultOptions = {
            headers: {
                'Content-Type': 'application/json',
            },
        };

        const finalOptions = { ...defaultOptions, ...options };

        try {
            const response = await fetch(url, finalOptions);
            const data = await response.json();

            if (!response.ok) {
                throw new Error(data.error || `HTTP ${response.status}`);
            }

            return data;
        } catch (error) {
            console.error(`API Error (${endpoint}):`, error);
            throw error;
        }
    }

    // Health & Status
    async health() {
        return this.request('/health');
    }

    async status() {
        return this.request('/status');
    }

    // Initialization
    async initialize(userProfile) {
        return this.request('/init', {
            method: 'POST',
            body: JSON.stringify(userProfile),
        });
    }

    // Voice Commands
    async processVoiceCommand(text) {
        return this.request('/voice/command', {
            method: 'POST',
            body: JSON.stringify({ text }),
        });
    }

    async listenVoice() {
        return this.request('/voice/listen', {
            method: 'POST',
        });
    }

    async speak(text) {
        return this.request('/voice/speak', {
            method: 'POST',
            body: JSON.stringify({ text }),
        });
    }

    // Camera
    async getCameraStatus() {
        return this.request('/camera/status');
    }

    async captureFromCamera() {
        return this.request('/camera/capture', {
            method: 'POST',
        });
    }

    async getCameraSnapshot() {
        return this.request('/camera/snapshot', {
            method: 'POST',
        });
    }

    // Email
    async connectEmail(email, password) {
        return this.request('/email/connect', {
            method: 'POST',
            body: JSON.stringify({ email, password }),
        });
    }

    async getEmails(limit = 10) {
        return this.request(`/email/inbox?limit=${limit}`);
    }

    // Documents
    async readDocument(filePath) {
        return this.request('/document/read', {
            method: 'POST',
            body: JSON.stringify({ file_path: filePath }),
        });
    }

    async uploadAndReadDocument(file) {
        const formData = new FormData();
        formData.append('file', file);

        return fetch(`${this.baseURL}/document/read`, {
            method: 'POST',
            body: formData,
        }).then(res => res.json());
    }

    // Voice Cloning
    async storeVoiceClone(voiceName) {
        return this.request('/voice/clone/store', {
            method: 'POST',
            body: JSON.stringify({ voice_name: voiceName }),
        });
    }

    async listVoices() {
        return this.request('/voice/clone/list');
    }

    async setActiveVoice(voiceName) {
        return this.request('/voice/clone/set', {
            method: 'POST',
            body: JSON.stringify({ voice_name: voiceName }),
        });
    }

    // Alarms & Scheduling
    async addAlarm(name, time, repeatDaily = false) {
        return this.request('/alarm/add', {
            method: 'POST',
            body: JSON.stringify({
                name,
                time,
                repeat_daily: repeatDaily,
            }),
        });
    }

    async listAlarms() {
        return this.request('/alarm/list');
    }

    async addSchedule(name, date, time = null, description = null) {
        return this.request('/schedule/add', {
            method: 'POST',
            body: JSON.stringify({
                name,
                date,
                time,
                description,
            }),
        });
    }

    async getUpcomingEvents(days = 7) {
        return this.request(`/schedule/upcoming?days=${days}`);
    }

    // User Profile
    async setProfile(profile) {
        return this.request('/profile/set', {
            method: 'POST',
            body: JSON.stringify(profile),
        });
    }

    async getProfile() {
        return this.request('/profile/get');
    }

    // Memory
    async getConversationHistory(limit = 50, days = 30) {
        return this.request(`/memory/history?limit=${limit}&days=${days}`);
    }

    // Security
    async getSecurityReport() {
        return this.request('/security/report');
    }
}

// Export API instance
const api = new VoiceAIAPI();
