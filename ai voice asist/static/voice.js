class VoiceHandler {
    constructor() {
        this.recognition = new (window.SpeechRecognition || window.webkitSpeechRecognition)();
        this.recognition.continuous = true;
        this.recognition.interimResults = true;
        this.setupRecognition();
    }

    setupRecognition() {
        this.recognition.onstart = () => {
            console.log('Voice recognition started');
        };

        this.recognition.onresult = (event) => {
            const transcript = Array.from(event.results)
                .map(result => result[0])
                .map(result => result.transcript)
                .join('');

            if (event.results[0].isFinal) {
                // Send transcript to Streamlit
                window.parent.postMessage({
                    type: 'streamlit:setComponentValue',
                    value: JSON.stringify({
                        type: 'transcript',
                        content: transcript
                    })
                }, '*');

                // Check for stop command
                if (transcript.toLowerCase().includes('stop')) {
                    this.stopListening();
                }
            }
        };

        this.recognition.onerror = (event) => {
            console.error('Voice recognition error:', event.error);
        };

        this.recognition.onend = () => {
            console.log('Voice recognition ended');
        };
    }

    startListening() {
        this.recognition.start();
    }

    stopListening() {
        this.recognition.stop();
    }
}

// Initialize voice handler
const voiceHandler = new VoiceHandler();

// Expose to global scope for button click handlers
window.voiceHandler = voiceHandler; 