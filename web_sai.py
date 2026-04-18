import streamlit as st
import openai
import re
import app_launcher
from config import OPENAI_API_KEY
from app_launcher import open_app, search_web
from media_player import play_song, play_video, stop_media
import base64
import os
import streamlit.components.v1 as components

client = openai.OpenAI(api_key=OPENAI_API_KEY)


def get_ai_response(query, history=None):
    messages = [
        {
            "role": "system",
            "content": (
                "You are Sai, an intelligent and proactive AI voice assistant. "
                "Answer every question fully and conversationally, like a helpful chat companion. "
                "Use a friendly WhatsApp-style tone, but provide clear, accurate information. "
                "If the user asks for an action, explain what you are doing and suggest the next step. "
                "Do not say you are limited or that your knowledge access is restricted."
            )
        }
    ]

    if history:
        for item in history:
            if item.startswith("You:"):
                messages.append({"role": "user", "content": item[4:].strip()})
            elif item.startswith("Sai:"):
                messages.append({"role": "assistant", "content": item[4:].strip()})

    messages.append({"role": "user", "content": query})

    for attempt in range(2):
        try:
            print(f"Calling OpenAI API... attempt {attempt + 1}")
            response = client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=messages,
                max_tokens=250,
                temperature=0.7
            )
            print("API call successful")
            return response.choices[0].message.content.strip()
        except Exception as e:
            print(f"OpenAI error (attempt {attempt + 1}): {str(e)}")
            if "quota" in str(e).lower() or "insufficient_quota" in str(e):
                return "OpenAI service is unavailable because your API quota is exhausted. Please update your key or billing details to continue."
            if attempt == 1:
                break

    return "Sorry, I couldn't reach the AI service right now. Please check your internet connection or API key and try again."


def format_number(value):
    if isinstance(value, float) and value.is_integer():
        return str(int(value))
    return str(value)


def compute_math_expression(expr):
    expr_clean = expr.replace("^", "**")
    expr_clean = expr_clean.replace(" ", "")
    if not re.fullmatch(r"[0-9\.\+\-\*\/\^\(\)]+", expr_clean):
        return None
    try:
        result = eval(expr_clean, {"__builtins__": None}, {})
        return result
    except Exception:
        return None


def parse_math_command(command):
    command = command.lower().strip()
    embedded = command
    match = re.match(r'^(?:what is|calculate)\s+(.+)$', command)
    if match:
        embedded = match.group(1).strip()

    if re.fullmatch(r"[0-9\.\+\-\*\/\^\(\)\s]+", embedded):
        result = compute_math_expression(embedded)
        if result is not None:
            return f"The answer is {format_number(result)}"

    add_match = re.search(r'add\s+(-?[0-9]+(?:\.[0-9]+)?)\s+(?:and|to)\s+(-?[0-9]+(?:\.[0-9]+)?)', command)
    if add_match:
        return f"The answer is {format_number(float(add_match.group(1)) + float(add_match.group(2)))}"

    plus_match = re.search(r'(-?[0-9]+(?:\.[0-9]+)?)\s*(?:\+|plus)\s*(-?[0-9]+(?:\.[0-9]+)?)', command)
    if plus_match and not command.startswith("play"):
        return f"The answer is {format_number(float(plus_match.group(1)) + float(plus_match.group(2)))}"

    sub_match = re.search(r'(?:subtract|minus)\s+(-?[0-9]+(?:\.[0-9]+)?)\s+(?:from|and)\s+(-?[0-9]+(?:\.[0-9]+)?)', command)
    if sub_match:
        return f"The answer is {format_number(float(sub_match.group(2)) - float(sub_match.group(1)))}"

    minus_match = re.search(r'(-?[0-9]+(?:\.[0-9]+)?)\s*(?:-|minus)\s*(-?[0-9]+(?:\.[0-9]+)?)', command)
    if minus_match and not command.startswith("play"):
        return f"The answer is {format_number(float(minus_match.group(1)) - float(minus_match.group(2)))}"

    mul_match = re.search(r'(?:multiply|times)\s+(-?[0-9]+(?:\.[0-9]+)?)\s+(?:by)\s+(-?[0-9]+(?:\.[0-9]+)?)', command)
    if mul_match:
        return f"The answer is {format_number(float(mul_match.group(1)) * float(mul_match.group(2)))}"

    div_match = re.search(r'(?:divide|divided by)\s+(-?[0-9]+(?:\.[0-9]+)?)\s+(?:by)\s+(-?[0-9]+(?:\.[0-9]+)?)', command)
    if div_match:
        divisor = float(div_match.group(2))
        if divisor == 0:
            return "Cannot divide by zero."
        return f"The answer is {format_number(float(div_match.group(1)) / divisor)}"

    square_match = re.search(r'(?:square of|square)\s+(-?[0-9]+(?:\.[0-9]+)?)', command)
    if square_match:
        value = float(square_match.group(1))
        return f"The answer is {format_number(value ** 2)}"

    squared_match = re.search(r'(-?[0-9]+(?:\.[0-9]+)?)\s*(?:squared)', command)
    if squared_match:
        value = float(squared_match.group(1))
        return f"The answer is {format_number(value ** 2)}"

    cube_match = re.search(r'(?:cube of|cube)\s+(-?[0-9]+(?:\.[0-9]+)?)', command)
    if cube_match:
        value = float(cube_match.group(1))
        return f"The answer is {format_number(value ** 3)}"

    cubed_match = re.search(r'(-?[0-9]+(?:\.[0-9]+)?)\s*(?:cubed)', command)
    if cubed_match:
        value = float(cubed_match.group(1))
        return f"The answer is {format_number(value ** 3)}"

    cube_root_match = re.search(r'(?:cube root of|cuberoot of|cube root)\s+(-?[0-9]+(?:\.[0-9]+)?)', command)
    if cube_root_match:
        value = float(cube_root_match.group(1))
        return f"The answer is {format_number(value ** (1/3))}"

    sqrt_match = re.search(r'(?:square root of|sqrt of|sqrt|root of)\s+(-?[0-9]+(?:\.[0-9]+)?)', command)
    if sqrt_match:
        value = float(sqrt_match.group(1))
        if value < 0:
            return "Cannot compute square root of a negative number."
        return f"The answer is {format_number(value ** 0.5)}"

    return None


def parse_command(command, history=None):
    command = command.lower().strip()

    small_talk_responses = {
        "hi": "Hey! I'm Sai, your AI assistant. How can I help you today?",
        "hello": "Hello! I'm Sai. What can I do for you today?",
        "hey": "Hi there! Sai here. Ready when you are.",
        "hey sai": "Hey! I'm Sai, your AI assistant. How can I assist you?",
        "hi sai": "Hi! I am Sai, your AI assistant. What would you like to do?",
        "good morning": "Good morning! I'm Sai. How can I support you today?",
        "good afternoon": "Good afternoon! What can I help you with?",
        "good evening": "Good evening! I'm ready when you are.",
        "what's up": "Not much — I'm here to help. What can I do for you?",
        "whats up": "I'm here and ready to assist. What's on your mind?",
        "how are you": "I'm doing great, thank you! I'm here to help with anything you need.",
        "how are you doing": "I'm doing well! What can I do for you today?",
        "thank you": "You're welcome! Happy to help.",
        "thanks": "Anytime! Let me know if you'd like anything else.",
        "thanks sai": "You're welcome! I'm here whenever you need me.",
        "what can you do": "I can answer questions, search the web, open apps, play media, and more. Just say the command!",
        "what are your skills": "I can chat, search, open apps, do math, and help with tasks — just ask!",
        "you are awesome": "Thanks! You're awesome too. Let me know how I can help.",
        "you are great": "Thank you! I'm glad to help. What would you like to do next?"
    }

    if command in small_talk_responses:
        return small_talk_responses[command]

    if any(command.startswith(trigger + " ") for trigger in small_talk_responses):
        if command.startswith("how are you"):
            return small_talk_responses["how are you"]
        if command.startswith("what can you do"):
            return small_talk_responses["what can you do"]
        if command.startswith("what are your skills"):
            return small_talk_responses["what are your skills"]

    if "open whatsapp" in command:
        result = open_app("whatsapp")
        return result

    elif "open instagram" in command:
        result = open_app("instagram")
        return result

    elif "open facebook" in command:
        result = open_app("facebook")
        return result

    elif "search instagram" in command or "instagram search" in command:
        query = command.replace("search instagram", "").replace("instagram search", "").strip()
        query = query.strip(' "\'')
        if query.startswith("for "):
            query = query[4:].strip()
        if not query:
            return "What would you like to search for on Instagram?"
        result = open_app("instagram")
        return result

    elif "search facebook" in command or "facebook search" in command:
        query = command.replace("search facebook", "").replace("facebook search", "").strip()
        query = query.strip(' "\'')
        if query.startswith("for "):
            query = query[4:].strip()
        if not query:
            return "What would you like to search for on Facebook?"
        result = app_launcher.search_social_media("facebook", query)
        return result

    elif "search whatsapp" in command or "whatsapp search" in command:
        query = command.replace("search whatsapp", "").replace("whatsapp search", "").strip()
        query = query.strip(' "\'')
        if query.startswith("for "):
            query = query[4:].strip()
        result = app_launcher.search_social_media("whatsapp", query)
        return result

    elif command.startswith("search"):
        query = command[len("search"):].strip()
        query = query.strip(' "\'')
        if query.startswith("for "):
            query = query[4:].strip()

        if not query:
            return "Please tell me what you want to search for."

        parts = query.split(" ", 1)
        if parts[0] in ["instagram", "facebook", "whatsapp"] and len(parts) > 1:
            return app_launcher.search_social_media(parts[0], parts[1].strip())

        return search_web(query)

    elif command.startswith("learn"):
        query = command[len("learn"):].strip()
        query = query.strip(' "\'')
        if query.startswith("about "):
            query = query[6:].strip()
        if not query:
            return "Please tell me what subject you want to learn."
        return app_launcher.play_youtube_lecture(query)

    math_result = parse_math_command(command)
    if math_result is not None:
        return math_result

    elif command.startswith("play "):
        query = command[5:].strip()
        query = query.strip(' "\'')
        if query and query not in ["song", "music", "video"]:
            return app_launcher.play_youtube(query)
        elif "play song" in command or "play music" in command:
            return "Playing a song... (Note: Media playback requires file paths to be configured)"
        elif "play video" in command:
            return "Playing a video... (Note: Media playback requires file paths to be configured)"

    elif "stop" in command:
        stop_media()
        return "Stopped playback"

    elif command.startswith("open "):
        app = command.replace("open", "").strip()
        result = open_app(app)
        return result

    else:
        return get_ai_response(command, history=history)

# Page configuration
st.set_page_config(
    page_title="Sai AI Assistant",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Enhanced Custom CSS for modern, beautiful styling
st.markdown("""
<style>
    /* Import Google Fonts */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

    /* Global styles */
    * {
        font-family: 'Inter', sans-serif;
    }

    /* Main container */
    .main {
        background: linear-gradient(135deg, #0f0f23 0%, #1a1a2e 25%, #16213e 50%, #0f3460 75%, #1a1a2e 100%);
        min-height: 100vh;
        position: relative;
        overflow: hidden;
    }

    .main::before {
        content: '';
        position: absolute;
        top: 0;
        left: 0;
        right: 0;
        bottom: 0;
        background:
            radial-gradient(circle at 20% 80%, rgba(120, 119, 198, 0.3) 0%, transparent 50%),
            radial-gradient(circle at 80% 20%, rgba(255, 119, 198, 0.3) 0%, transparent 50%),
            radial-gradient(circle at 40% 40%, rgba(120, 219, 255, 0.2) 0%, transparent 50%);
        animation: backgroundFloat 20s ease-in-out infinite;
    }

    @keyframes backgroundFloat {
        0%, 100% { transform: translateY(0px) rotate(0deg); }
        33% { transform: translateY(-10px) rotate(1deg); }
        66% { transform: translateY(10px) rotate(-1deg); }
    }

    /* Header styling */
    .main-header {
        text-align: center;
        background: linear-gradient(45deg, #ff6b6b, #4ecdc4, #45b7d1, #f093fb, #f5576c, #4facfe, #00f2fe, #43e97b, #38f9d7);
        background-size: 400% 400%;
        animation: gradientShift 3s ease infinite, glow 2s ease-in-out infinite alternate;
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        font-size: 4.5em;
        font-weight: 800;
        margin-bottom: 20px;
        text-shadow:
            0 0 20px rgba(255, 107, 107, 0.5),
            0 0 40px rgba(78, 205, 196, 0.3),
            0 0 60px rgba(69, 183, 209, 0.2);
        position: relative;
        z-index: 10;
    }

    @keyframes glow {
        from { filter: brightness(1) drop-shadow(0 0 20px rgba(255, 107, 107, 0.5)); }
        to { filter: brightness(1.2) drop-shadow(0 0 30px rgba(255, 107, 107, 0.8)); }
    }

    @keyframes gradientShift {
        0% { background-position: 0% 50%; }
        50% { background-position: 100% 50%; }
        100% { background-position: 0% 50%; }
    }

    /* Welcome section */
    .welcome-card {
        background: rgba(15, 15, 35, 0.85);
        backdrop-filter: blur(25px);
        border-radius: 25px;
        padding: 35px;
        margin: 25px 0;
        box-shadow:
            0 8px 32px rgba(0, 0, 0, 0.3),
            0 0 0 1px rgba(255, 255, 255, 0.1),
            inset 0 1px 0 rgba(255, 255, 255, 0.1);
        border: 1px solid rgba(255, 255, 255, 0.15);
        position: relative;
        z-index: 5;
        animation: cardGlow 4s ease-in-out infinite alternate;
    }

    @keyframes cardGlow {
        from { box-shadow: 0 8px 32px rgba(0, 0, 0, 0.1), 0 0 0 1px rgba(255, 255, 255, 0.2), inset 0 1px 0 rgba(255, 255, 255, 0.1); }
        to { box-shadow: 0 8px 32px rgba(255, 107, 107, 0.15), 0 0 0 1px rgba(255, 107, 107, 0.3), inset 0 1px 0 rgba(255, 255, 255, 0.2); }
    }

    /* Input cards */
    .input-card {
        background: rgba(15, 15, 35, 0.85);
        backdrop-filter: blur(25px);
        border-radius: 20px;
        padding: 30px;
        margin: 20px 0;
        box-shadow:
            0 8px 32px rgba(0, 0, 0, 0.3),
            0 0 0 1px rgba(255, 255, 255, 0.1),
            inset 0 1px 0 rgba(255, 255, 255, 0.1);
        border: 1px solid rgba(255, 255, 255, 0.15);
        transition: all 0.4s cubic-bezier(0.175, 0.885, 0.32, 1.275);
        position: relative;
        z-index: 5;
        overflow: hidden;
    }

    .input-card::before {
        content: '';
        position: absolute;
        top: 0;
        left: -100%;
        width: 100%;
        height: 100%;
        background: linear-gradient(90deg, transparent, rgba(255, 107, 107, 0.1), transparent);
        transition: left 0.5s;
    }

    .input-card:hover {
        transform: translateY(-8px) scale(1.02);
        box-shadow:
            0 20px 60px rgba(0, 0, 0, 0.15),
            0 0 0 1px rgba(255, 107, 107, 0.3),
            inset 0 1px 0 rgba(255, 255, 255, 0.2);
    }

    .input-card:hover::before {
        left: 100%;
    }

    /* Response box */
    .response-box {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 50%, #f093fb 100%);
        color: white;
        padding: 25px;
        border-radius: 20px;
        margin: 20px 0;
        box-shadow:
            0 8px 32px rgba(102, 126, 234, 0.3),
            0 0 0 1px rgba(255, 255, 255, 0.1),
            inset 0 1px 0 rgba(255, 255, 255, 0.2);
        border: 1px solid rgba(255, 255, 255, 0.2);
        animation: fadeIn 0.6s ease-in, responseGlow 2s ease-in-out infinite alternate;
        position: relative;
        z-index: 5;
        overflow: hidden;
    }

    .response-box::before {
        content: '';
        position: absolute;
        top: -50%;
        left: -50%;
        width: 200%;
        height: 200%;
        background: conic-gradient(from 0deg, transparent, rgba(255, 255, 255, 0.1), transparent);
        animation: rotate 4s linear infinite;
        opacity: 0;
        transition: opacity 0.3s ease;
    }

    .response-box:hover::before {
        opacity: 1;
    }

    /* Quick command buttons */
    .quick-btn {
        background: linear-gradient(45deg, #ff6b6b, #4ecdc4, #45b7d1, #f093fb);
        background-size: 300% 300%;
        animation: buttonGradient 3s ease infinite;
        color: white;
        border: none;
        border-radius: 30px;
        padding: 15px 25px;
        margin: 8px;
        font-weight: 600;
        font-size: 14px;
        cursor: pointer;
        transition: all 0.4s cubic-bezier(0.175, 0.885, 0.32, 1.275);
        box-shadow:
            0 4px 20px rgba(255, 107, 107, 0.3),
            inset 0 1px 0 rgba(255, 255, 255, 0.2);
        position: relative;
        z-index: 5;
        overflow: hidden;
    }

    .quick-btn::before {
        content: '';
        position: absolute;
        top: 0;
        left: -100%;
        width: 100%;
        height: 100%;
        background: linear-gradient(90deg, transparent, rgba(255, 255, 255, 0.2), transparent);
        transition: left 0.5s;
    }

    .quick-btn:hover {
        transform: translateY(-5px) scale(1.05);
        box-shadow:
            0 12px 40px rgba(255, 107, 107, 0.4),
            0 0 0 1px rgba(255, 255, 255, 0.1),
            inset 0 1px 0 rgba(255, 255, 255, 0.3);
    }

    .quick-btn:hover::before {
        left: 100%;
    }

    @keyframes buttonGradient {
        0% { background-position: 0% 50%; }
        50% { background-position: 100% 50%; }
        100% { background-position: 0% 50%; }
    }

    /* Section headers */
    .section-header {
        color: #fff;
        font-size: 2.2em;
        font-weight: 700;
        margin: 50px 0 25px 0;
        text-align: center;
        background: linear-gradient(45deg, #ff6b6b, #4ecdc4, #45b7d1, #f093fb, #f5576c);
        background-size: 300% 300%;
        animation: gradientShift 3s ease infinite;
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        text-shadow: 0 0 30px rgba(255, 107, 107, 0.5);
        position: relative;
        z-index: 10;
    }

    /* Footer */
    .footer {
        text-align: center;
        color: rgba(255, 255, 255, 0.9);
        margin-top: 50px;
        padding: 25px;
        background: rgba(10, 10, 25, 0.9);
        border-radius: 20px;
        backdrop-filter: blur(30px);
        box-shadow:
            0 8px 32px rgba(0, 0, 0, 0.3),
            inset 0 1px 0 rgba(255, 255, 255, 0.1);
        border: 1px solid rgba(255, 255, 255, 0.1);
        position: relative;
        z-index: 5;
    }

    /* Streamlit overrides */
    .stButton>button {
        background: linear-gradient(45deg, #ff6b6b, #4ecdc4, #45b7d1, #f093fb) !important;
        background-size: 300% 300% !important;
        animation: buttonGradient 3s ease infinite !important;
        color: white !important;
        border: none !important;
        border-radius: 30px !important;
        padding: 15px 35px !important;
        font-weight: 600 !important;
        font-size: 16px !important;
        transition: all 0.4s cubic-bezier(0.175, 0.885, 0.32, 1.275) !important;
        box-shadow:
            0 4px 20px rgba(255, 107, 107, 0.3) !important,
            inset 0 1px 0 rgba(255, 255, 255, 0.2) !important;
        position: relative !important;
        overflow: hidden !important;
    }

    .stButton>button::before {
        content: '' !important;
        position: absolute !important;
        top: 0 !important;
        left: -100% !important;
        width: 100% !important;
        height: 100% !important;
        background: linear-gradient(90deg, transparent, rgba(255, 255, 255, 0.2), transparent) !important;
        transition: left 0.5s !important;
    }

    .stButton>button:hover {
        transform: translateY(-5px) scale(1.05) !important;
        box-shadow:
            0 12px 40px rgba(255, 107, 107, 0.4) !important,
            0 0 0 1px rgba(255, 255, 255, 0.1) !important,
            inset 0 1px 0 rgba(255, 255, 255, 0.3) !important;
    }

    .stButton>button:hover::before {
        left: 100% !important;
    }

    .stTextInput>div>div>input {
        border-radius: 25px !important;
        border: 2px solid rgba(255, 255, 255, 0.2) !important;
        background: rgba(15, 15, 35, 0.8) !important;
        backdrop-filter: blur(15px) !important;
        padding: 15px 25px !important;
        font-size: 16px !important;
        font-weight: 500 !important;
        color: #fff !important;
        transition: all 0.3s ease !important;
        box-shadow:
            0 4px 20px rgba(0, 0, 0, 0.2) !important,
            inset 0 1px 0 rgba(255, 255, 255, 0.1) !important;
    }

    .stTextInput>div>div>input:focus {
        border-color: #ff6b6b !important;
        box-shadow:
            0 0 0 3px rgba(255, 107, 107, 0.1) !important,
            0 8px 30px rgba(255, 107, 107, 0.2) !important,
            inset 0 1px 0 rgba(255, 255, 255, 0.2) !important;
        background: rgba(20, 20, 45, 0.9) !important;
    }

    /* Command history styling */
    .command-history {
        padding: 5px 0 !important;
        margin: 0 !important;
        line-height: 1.4 !important;
    }

    /* Hide Streamlit branding */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    .css-1rs6os {visibility: hidden;}
    .css-17ziqus {visibility: hidden;}


</style>
""", unsafe_allow_html=True)

# Initialize session state
if 'command_history' not in st.session_state:
    st.session_state.command_history = []
if 'listening' not in st.session_state:
    st.session_state.listening = False
if 'voice_processed' not in st.session_state:
    st.session_state.voice_processed = False

def process_command(command, speak=True, log_history=True):
    """Process voice/text commands"""
    command = command.lower().strip()

    if not command:
        response = "I didn't hear anything. Please try again."
        if speak:
            text_to_speech_web(response)
        return response

    if log_history:
        st.session_state.command_history.append(f"You: {command}")

    response = parse_command(command, history=st.session_state.command_history)

    if log_history:
        st.session_state.command_history.append(f"Sai: {response}")

    if speak:
        text_to_speech_web(response)

    return response

def text_to_speech_web(text):
    """Convert text to speech for web using browser's Speech Synthesis API"""
    # Escape quotes and newlines for JavaScript
    safe_text = text.replace('"', '\\"').replace('\n', ' ').replace('\r', ' ')

    # JavaScript code to speak the text
    js_code = f"""
    <script>
    if ('speechSynthesis' in window) {{
        var utterance = new SpeechSynthesisUtterance("{safe_text}");
        utterance.rate = 0.9;  // Slightly slower for clarity
        utterance.pitch = 1;
        utterance.volume = 0.8;

        // Try to use a female voice if available
        var voices = speechSynthesis.getVoices();
        for (var i = 0; i < voices.length; i++) {{
            if (voices[i].name.toLowerCase().includes('female') ||
                voices[i].name.toLowerCase().includes('zira') ||
                voices[i].name.toLowerCase().includes('samantha')) {{
                utterance.voice = voices[i];
                break;
            }}
        }}

        speechSynthesis.speak(utterance);
    }}
    </script>
    """

    # Use Streamlit's HTML component to execute the JavaScript
    st.components.v1.html(js_code, height=100, width=100)



def show_listening_animation():
    """Show visual feedback that the assistant is listening for voice input"""
    st.info("🎤 **Sai is listening...** Speak now!")
    assistant_emoji = "🤖"
    assistant_name = "Sai"

    # Optional: Add a simple animation or visual indicator
    listening_html = f"""
    <div style="text-align: center; margin: 10px 0;">
        <div style="display: inline-block; animation: pulse 1.5s infinite;">
            <span style="font-size: 2em;">{assistant_emoji}</span>
        </div>
        <div style="color: #ffda72; margin-top: 5px; font-weight: bold;">
            {assistant_name} is listening for your voice...
        </div>
    </div>
    <style>
    @keyframes pulse {{
        0% {{ transform: scale(1); opacity: 1; }}
        50% {{ transform: scale(1.1); opacity: 0.7; }}
        100% {{ transform: scale(1); opacity: 1; }}
    }}
    </style>
    """
    st.markdown(listening_html, unsafe_allow_html=True)


def render_single_voice_recognition():
    """Single-shot speech recognition for normal mode."""
    import time
    unique_id = str(int(time.time() * 1000))

    js_code = f"""
    <script>
    (function() {{
        var recognitionId = 'single-listen-{unique_id}';

        function startRecognition() {{
            var SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
            if (!SpeechRecognition) {{
                console.error('Browser speech recognition not supported');
                return;
            }}

            var recognition = new SpeechRecognition();
            recognition.lang = 'en-US';
            recognition.interimResults = false;
            recognition.maxAlternatives = 1;
            recognition.continuous = false;

            recognition.onstart = function() {{
                console.log('🎤 Listening started...');
            }};

            recognition.onresult = function(event) {{
                if (event.results && event.results.length > 0) {{
                    var transcript = event.results[event.results.length - 1][0].transcript;
                    var timestamp = Date.now();
                    console.log('✅ Transcript:', transcript);
                    
                    // Use query params to pass voice data
                    var url = window.location.pathname + '?voice=' + encodeURIComponent(transcript) + '&ts=' + timestamp;
                    window.location.href = url;
                }}
            }};

            recognition.onerror = function(event) {{
                console.error('Speech recognition error:', event.error);
                if (event.error === 'not-allowed' || event.error === 'service-not-allowed') {{
                    console.error('Microphone permission denied');
                }} else if (event.error === 'no-speech') {{
                    console.log('No speech detected, retrying...');
                    setTimeout(startRecognition, 500);
                    return;
                }}
            }};

            recognition.onend = function() {{
                console.log('🎤 Listening ended');
            }};

            try {{
                recognition.start();
                console.log('🎤 Speech recognition started');
            }} catch (e) {{
                console.error('Error starting recognition:', e);
            }}
        }}

        // Start listening
        startRecognition();
    }})();
    </script>
    """
    st.components.v1.html(js_code, height=50, width=50)

# Main UI
st.markdown('<h1 class="main-header">🤖 Sai AI Assistant</h1>', unsafe_allow_html=True)

# Welcome section with enhanced styling
st.markdown("""
<div class="welcome-card">
    <h2 style="text-align: center; color: #fff; margin-bottom: 20px; text-shadow: 0 0 20px rgba(255, 107, 107, 0.5);">🚀 Welcome to Your Advanced Agentic AI Assistant!</h2>
    <p style="text-align: center; font-size: 18px; color: rgba(255, 255, 255, 0.9); margin-bottom: 20px;">
        I'm Sai, your agentic AI voice assistant powered by cutting-edge AI technology!
    </p>
    <div style="display: flex; justify-content: center; flex-wrap: wrap; gap: 25px;">
        <div style="text-align: center; background: linear-gradient(135deg, rgba(255, 107, 107, 0.1), rgba(78, 205, 196, 0.1)); padding: 20px; border-radius: 15px; border: 1px solid rgba(255, 107, 107, 0.2); backdrop-filter: blur(10px); transition: all 0.3s ease; box-shadow: 0 4px 20px rgba(255, 107, 107, 0.1);">
            <span style="font-size: 2.5em; filter: drop-shadow(0 0 10px rgba(255, 107, 107, 0.5));">🗣️</span><br>
            <strong style="color: #ff6b6b; font-size: 1.1em;">Voice Commands</strong><br>
            <small style="color: #666;">Speak naturally with AI</small>
        </div>
        <div style="text-align: center; background: linear-gradient(135deg, rgba(78, 205, 196, 0.1), rgba(69, 183, 209, 0.1)); padding: 20px; border-radius: 15px; border: 1px solid rgba(78, 205, 196, 0.2); backdrop-filter: blur(10px); transition: all 0.3s ease; box-shadow: 0 4px 20px rgba(78, 205, 196, 0.1);">
            <span style="font-size: 2.5em; filter: drop-shadow(0 0 10px rgba(78, 205, 196, 0.5));">💻</span><br>
            <strong style="color: #4ecdc4; font-size: 1.1em;">App Control</strong><br>
            <small style="color: #666;">Launch applications</small>
        </div>
        <div style="text-align: center; background: linear-gradient(135deg, rgba(69, 183, 209, 0.1), rgba(240, 147, 251, 0.1)); padding: 20px; border-radius: 15px; border: 1px solid rgba(69, 183, 209, 0.2); backdrop-filter: blur(10px); transition: all 0.3s ease; box-shadow: 0 4px 20px rgba(69, 183, 209, 0.1);">
            <span style="font-size: 2.5em; filter: drop-shadow(0 0 10px rgba(69, 183, 209, 0.5));">🔍</span><br>
            <strong style="color: #45b7d1; font-size: 1.1em;">Web Search</strong><br>
            <small style="color: #666;">Find anything online</small>
        </div>
        <div style="text-align: center; background: linear-gradient(135deg, rgba(240, 147, 251, 0.1), rgba(245, 87, 108, 0.1)); padding: 20px; border-radius: 15px; border: 1px solid rgba(240, 147, 251, 0.2); backdrop-filter: blur(10px); transition: all 0.3s ease; box-shadow: 0 4px 20px rgba(240, 147, 251, 0.1);">
            <span style="font-size: 2.5em; filter: drop-shadow(0 0 10px rgba(240, 147, 251, 0.5));">🎵</span><br>
            <strong style="color: #f093fb; font-size: 1.1em;">Media Player</strong><br>
            <small style="color: #666;">Play music & videos</small>
        </div>
        <div style="text-align: center; background: linear-gradient(135deg, rgba(245, 87, 108, 0.1), rgba(79, 172, 254, 0.1)); padding: 20px; border-radius: 15px; border: 1px solid rgba(245, 87, 108, 0.2); backdrop-filter: blur(10px); transition: all 0.3s ease; box-shadow: 0 4px 20px rgba(245, 87, 108, 0.1);">
            <span style="font-size: 2.5em; filter: drop-shadow(0 0 10px rgba(245, 87, 108, 0.5));">🧮</span><br>
            <strong style="color: #f5576c; font-size: 1.1em;">Math Solver</strong><br>
            <small style="color: #666;">Calculate instantly</small>
        </div>
        <div style="text-align: center; background: linear-gradient(135deg, rgba(79, 172, 254, 0.1), rgba(255, 107, 107, 0.1)); padding: 20px; border-radius: 15px; border: 1px solid rgba(79, 172, 254, 0.2); backdrop-filter: blur(10px); transition: all 0.3s ease; box-shadow: 0 4px 20px rgba(79, 172, 254, 0.1);">
            <span style="font-size: 2.5em; filter: drop-shadow(0 0 10px rgba(79, 172, 254, 0.5));">📚</span><br>
            <strong style="color: #4facfe; font-size: 1.1em;">Learning Hub</strong><br>
            <small style="color: #666;">Educational content</small>
        </div>
    </div>
</div>
""", unsafe_allow_html=True)

# Process browser voice result if present
query_params = st.query_params
if 'voice' in query_params:
    voice_input = query_params.get('voice')
    if isinstance(voice_input, list):
        voice_input = voice_input[0]
    
    voice_timestamp = query_params.get('ts')
    if isinstance(voice_timestamp, list):
        voice_timestamp = voice_timestamp[0]
    else:
        voice_timestamp = '0'

    current_voice_key = f"voice_processed_{voice_timestamp}"

    if voice_input and not st.session_state.get(current_voice_key, False):
        st.session_state[current_voice_key] = True
        st.session_state.listening = False

        response = process_command(voice_input)
        st.success(f"🎤 Heard: **{voice_input}**")
        st.markdown(f'<div class="response-box">💬 {response}</div>', unsafe_allow_html=True)
        
        # Clear query params using the newer API
        st.query_params.clear()

# Welcome speech - only speak once when the app loads
if 'welcome_spoken' not in st.session_state:
    st.session_state.welcome_spoken = True
    text_to_speech_web("Hi, I am Sai, your agentic AI voice assistant. How can I help you today?")

# Manual welcome button
if st.button("🔊 Hear Introduction", help="Click to hear the welcome message again"):
    text_to_speech_web("Hi, I am Sai, your agentic AI voice assistant. How can I help you today?")

# Speech test button
if st.button("🗣️ Test Speech", help="Test if your browser supports speech synthesis"):
    st.info("🗣️ **Testing speech synthesis...**")
    text_to_speech_web("Hello! This is a test of speech synthesis. If you can hear this, your browser supports text-to-speech!")

# Input sections with enhanced cards
col1, col2 = st.columns(2)

with col1:
    st.markdown('<div class="input-card">', unsafe_allow_html=True)
    st.markdown('<h3 style="text-align: center; color: #fff; margin-bottom: 20px;">🎙️ Voice Input</h3>', unsafe_allow_html=True)

    if st.button("🎤 Start Listening", key="listen_button", help="Click to start voice recognition"):
        st.session_state.voice_processed = False
        st.session_state.listening = True
        show_listening_animation()
        render_single_voice_recognition()

    st.markdown('<div style="text-align:center; margin-top:15px; color:#ffda72;">Tip: Use Chrome or Edge for browser voice input, and allow your mic when prompted.</div>', unsafe_allow_html=True)

    st.markdown('</div>', unsafe_allow_html=True)

with col2:
    st.markdown('<div class="input-card">', unsafe_allow_html=True)
    st.markdown('<h3 style="text-align: center; color: #fff; margin-bottom: 20px;">📝 Text Input</h3>', unsafe_allow_html=True)

    text_command = st.text_input("Type your command here:", key="text_input", placeholder="e.g., 'open notepad', 'search physics', 'play music'")

    col_a, col_b = st.columns([3, 1])
    with col_a:
        pass
    with col_b:
        send_clicked = st.button("🚀 Send", key="send_button")
    
    if send_clicked and text_command:
        response = process_command(text_command)
        st.markdown(f'<div class="response-box">💬 {response}</div>', unsafe_allow_html=True)
    elif send_clicked and not text_command:
        st.warning("Please type a command first!")

    st.markdown('</div>', unsafe_allow_html=True)

# Command history with enhanced styling
st.markdown('<h2 class="section-header">📜 Recent Commands</h2>', unsafe_allow_html=True)
if st.session_state.command_history:
    st.markdown('<div style="max-height: 300px; overflow-y: auto;">', unsafe_allow_html=True)
    for item in st.session_state.command_history[-10:]:  # Show last 10
        st.markdown(f'<div class="command-history">{item}</div>', unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)
else:
    st.info("💭 No commands yet. Try speaking or typing a command above!")

# Quick commands with enhanced styling
st.markdown('<h2 class="section-header">⚡ Quick Actions</h2>', unsafe_allow_html=True)
st.markdown('<p style="text-align: center; color: #666; margin-bottom: 20px;">Click any button below for instant commands!</p>', unsafe_allow_html=True)

quick_commands = [
    ("⏰ What time is it?", "What time is it?"),
    ("💬 Open WhatsApp", "Open WhatsApp"),
    ("📸 Open Instagram", "Open Instagram"),
    ("👥 Open Facebook", "Open Facebook"),
    ("🐱 Search for cats", "Search for cats"),
    ("📸 Search Instagram for cats", "Search Instagram for cats"),
    ("📰 Search Facebook for news", "Search Facebook for news"),
    ("🎵 Play Believer", "Play Believer by Imagine Dragons"),
    ("📚 Learn physics", "Learn physics"),
    ("🧮 Calculate 2+2", "2+2"),
    ("➕ Add numbers", "Add 5 and 7"),
    ("📝 Open notepad", "Open notepad"),
    ("😂 Tell me a joke", "Tell me a joke")
]

cols = st.columns(4)
for i, (display, cmd) in enumerate(quick_commands):
    with cols[i % 4]:
        if st.button(display, key=f"quick_{i}", help=f"Execute: {cmd}"):
            response = process_command(cmd)
            st.markdown(f'<div class="response-box">⚡ {response}</div>', unsafe_allow_html=True)

# Enhanced footer
st.markdown("""
<div class="footer">
    <h3 style="margin-bottom: 15px; background: linear-gradient(45deg, #ff6b6b, #4ecdc4, #45b7d1, #f093fb); -webkit-background-clip: text; -webkit-text-fill-color: transparent; background-clip: text;">⚡ Powered by Advanced Technology</h3>
    <div style="display: flex; justify-content: center; gap: 30px; margin-bottom: 15px;">
        <span style="color: #ff6b6b; font-weight: 600;">🤖 AI-Powered</span>
        <span style="color: #4ecdc4; font-weight: 600;">🎙️ Voice Recognition</span>
        <span style="color: #45b7d1; font-weight: 600;">🌐 Web Integration</span>
        <span style="color: #f093fb; font-weight: 600;">⚡ Real-time Processing</span>
    </div>
    <p style="margin: 0; font-size: 14px;">Built with ❤️ using Streamlit, OpenAI, Speech Recognition & Python</p>\n","
    <p style="margin: 10px 0 0 0; font-size: 12px; opacity: 0.8;">Experience the future of AI assistance today!</p>
</div>
""", unsafe_allow_html=True)