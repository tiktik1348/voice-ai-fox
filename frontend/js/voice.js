// Voice Processing Functions

class VoiceController {
    constructor() {
        this.isListening = false;
        this.isRecording = false;
        this.mediaRecorder = null;
        this.audioChunks = [];
        this.recognitionActive = false;
        this.initSpeechRecognition();
    }

    initSpeechRecognition() {
        // Browser's Web Speech API
        const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
        
        if (SpeechRecognition) {
            this.recognition = new SpeechRecognition();
            this.recognition.continuous = false;
            this.recognition.interimResults = true;
            this.recognition.lang = 'en-US';

            this.recognition.onstart = () => {
                this.isListening = true;
                ui.listenBtn.classList.add('recording');
                ui.addSystemMessage('Listening...');
            };

            this.recognition.onresult = (event) => {
                let transcript = '';
                for (let i = event.resultIndex; i < event.results.length; i++) {
                    transcript += event.results[i][0].transcript;
                }

                ui.textInput.value = transcript;
            };

            this.recognition.onerror = (event) => {
                ui.addErrorMessage(`Speech recognition error: ${event.error}`);
            };

            this.recognition.onend = () => {
                this.isListening = false;
                ui.listenBtn.classList.remove('recording');
                
                // Auto-send if text is recognized
                if (ui.textInput.value.trim()) {
                    ui.sendText();
                }
            };
        } else {
            console.warn('Speech Recognition API not supported in this browser');
        }
    }

    toggleListening() {
        if (!this.recognition) {
            ui.addErrorMessage('Speech Recognition not available in your browser');
            return;
        }

        if (this.isListening) {
            this.recognition.stop();
        } else {
            this.recognition.start();
        }
    }

    async recordVoice(durationSeconds = 10) {
        try {
            const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
            this.mediaRecorder = new MediaRecorder(stream);
            this.audioChunks = [];

            this.mediaRecorder.ondataavailable = (event) => {
                this.audioChunks.push(event.data);
            };

            this.mediaRecorder.onstop = async () => {
                const audioBlob = new Blob(this.audioChunks, { type: 'audio/webm' });
                await this.saveVoiceClone(audioBlob);
            };

            this.mediaRecorder.start();
            this.isRecording = true;

            // Auto-stop after duration
            setTimeout(() => {
                if (this.isRecording) {
                    this.stopRecording();
                }
            }, durationSeconds * 1000);

            // Update timer
            this.updateRecordingTimer(durationSeconds);
        } catch (error) {
            ui.addErrorMessage('Microphone access denied');
        }
    }

    stopRecording() {
        if (this.mediaRecorder && this.isRecording) {
            this.mediaRecorder.stop();
            this.isRecording = false;
            this.mediaRecorder.stream.getTracks().forEach(track => track.stop());
        }
    }

    updateRecordingTimer(duration) {
        const timerEl = document.getElementById('recording-timer');
        const timerSpan = document.getElementById('timer');
        timerEl.style.display = 'block';

        let elapsed = 0;
        const interval = setInterval(() => {
            elapsed++;
            timerSpan.textContent = elapsed;
            if (elapsed >= duration) {
                clearInterval(interval);
                timerEl.style.display = 'none';
            }
        }, 1000);
    }

    async saveVoiceClone(audioBlob) {
        try {
            const voiceName = prompt('Name this voice profile:', `Voice ${new Date().toLocaleTimeString()}`);
            if (!voiceName) return;

            const formData = new FormData();
            formData.append('voice_name', voiceName);
            formData.append('audio', audioBlob);

            await api.storeVoiceClone(voiceName);
            ui.addSystemMessage(`Voice profile "${voiceName}" saved successfully!`);
            ui.loadVoices();
        } catch (error) {
            ui.addErrorMessage('Failed to save voice profile');
        }
    }
}

// Initialize voice controller
const voiceController = new VoiceController();

// Update listen button handler
document.addEventListener('DOMContentLoaded', () => {
    const listenBtn = document.getElementById('listen-btn');
    if (listenBtn) {
        listenBtn.removeEventListener('click', () => ui.toggleListening());
        listenBtn.addEventListener('click', () => voiceController.toggleListening());
    }

    const recordVoiceBtn = document.getElementById('record-voice-btn');
    if (recordVoiceBtn) {
        recordVoiceBtn.addEventListener('click', () => {
            voiceController.recordVoice(10);
        });
    }
});
