import streamlit as st
import json
from pathlib import Path
from gemini_helper import get_gemini_response

# Configure page
st.set_page_config(
    page_title="AI Voice Assistant",
    page_icon="🎤",
    layout="centered"
)

# Initialize session state
if "listening" not in st.session_state:
    st.session_state.listening = False
if "messages" not in st.session_state:
    st.session_state.messages = []

# Main app
st.title("🎤 AI Voice Assistant")

# Add custom HTML and JavaScript
st.markdown("""
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/5.15.4/css/all.min.css">
    <style>
        #controls-container {
            display: flex;
            justify-content: center;
            gap: 20px;
            margin: 20px 0;
        }
        .control-button {
            font-size: 16px;
            padding: 12px 24px;
            border-radius: 25px;
            border: none;
            cursor: pointer;
            transition: all 0.3s ease;
            display: flex;
            align-items: center;
            gap: 8px;
        }
        .control-button.start {
            background: #4CAF50;
            color: white;
        }
        .control-button.stop {
            background: #ff4b4b;
            color: white;
        }
        .control-button:disabled {
            opacity: 0.6;
            cursor: not-allowed;
        }
        .control-button:not(:disabled):hover {
            transform: scale(1.05);
        }
        #language-selector {
            text-align: center;
            margin: 20px 0;
        }
        #language-select {
            padding: 8px 16px;
            font-size: 16px;
            border-radius: 8px;
            border: 1px solid #ccc;
        }
        .recording {
            animation: pulse 1.5s infinite;
        }
        @keyframes pulse {
            0% { box-shadow: 0 0 0 0 rgba(76, 175, 80, 0.4); }
            70% { box-shadow: 0 0 0 10px rgba(76, 175, 80, 0); }
            100% { box-shadow: 0 0 0 0 rgba(76, 175, 80, 0); }
        }
        #status {
            text-align: center;
            margin: 10px 0;
            font-style: italic;
            min-height: 24px;
        }
    </style>
""", unsafe_allow_html=True)

# Create columns for better layout
col1, col2, col3 = st.columns([1, 2, 1])

with col2:
    # Add buttons using Streamlit components
    start_button = st.button("🎤 Start Recording", key="start", use_container_width=True)
    stop_button = st.button("⏹️ Stop Recording", key="stop", use_container_width=True)
    
    # Language selector
    language = st.selectbox(
        "Select Language",
        options=["English", "Hindi", "Urdu"],
        format_func=lambda x: x,
        key="language"
    )

    # Status indicator
    status = st.empty()

# Create containers for the chat history
chat_container = st.container()

# Display chat history
with chat_container:
    for message in st.session_state.messages:
        if message["role"] == "user":
            st.markdown(f"**You:** {message['content']}")
        else:
            st.markdown(f"**Assistant:** {message['content']}")

# Add JavaScript for voice recognition
st.markdown("""
<script>
    const recognition = new (window.SpeechRecognition || window.webkitSpeechRecognition)();
    recognition.continuous = true;
    recognition.interimResults = true;

    function updateLanguage() {
        const lang = document.querySelector('select[aria-label="Select Language"]').value;
        switch(lang) {
            case 'English':
                recognition.lang = 'en-US';
                break;
            case 'Hindi':
                recognition.lang = 'hi-IN';
                break;
            case 'Urdu':
                recognition.lang = 'ur-PK';
                break;
        }
    }

    // Handle Start Recording
    document.querySelector('button[kind="primary"]').addEventListener('click', () => {
        updateLanguage();
        recognition.start();
        document.querySelector('.stButton button').disabled = true;
    });

    // Handle Stop Recording
    document.querySelector('button[kind="secondary"]').addEventListener('click', () => {
        recognition.stop();
        document.querySelector('.stButton button').disabled = false;
    });

    recognition.onresult = (event) => {
        const transcript = Array.from(event.results)
            .map(result => result[0])
            .map(result => result.transcript)
            .join('');

        if (event.results[0].isFinal) {
            window.parent.postMessage({
                type: 'streamlit:setComponentValue',
                value: JSON.stringify({
                    type: 'transcript',
                    content: transcript
                })
            }, '*');
        }
    };

    recognition.onerror = (event) => {
        console.error('Speech recognition error:', event.error);
    };
</script>
""", unsafe_allow_html=True)

# Handle voice input processing
if st.session_state.get('transcript'):
    user_input = st.session_state.transcript
    st.session_state.messages.append({"role": "user", "content": user_input})
    
    # Get AI response
    ai_response = get_gemini_response(user_input)
    st.session_state.messages.append({"role": "assistant", "content": ai_response})
    
    # Clear transcript
    st.session_state.transcript = None
    
    # Rerun to update chat
    st.experimental_rerun() 