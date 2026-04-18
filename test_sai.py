# Test script for Sai AI Assistant components

from text_to_speech import speak
from ai_response import get_ai_response
from app_launcher import open_app

def test_speech():
    speak("Hello, I am Sai. Testing text to speech.")

def test_ai():
    response = get_ai_response("What is 2+2?")
    print(f"AI Response: {response}")
    speak(response)

def test_app():
    result = open_app("notepad")
    print(result)
    speak(result)

if __name__ == "__main__":
    print("Testing Sai AI Assistant components...")
    test_speech()
    test_ai()
    test_app()
    print("Testing complete.")