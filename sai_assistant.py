from speech_to_text import listen
from command_parser import parse_command
from text_to_speech import speak

def main():
    speak("Hello, I am Sai, your AI voice assistant. How can I help you?")
    while True:
        command = listen()
        if command:
            if "exit" in command or "quit" in command:
                speak("Goodbye!")
                break
            parse_command(command)

if __name__ == "__main__":
    main()