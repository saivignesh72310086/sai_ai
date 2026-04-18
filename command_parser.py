import re

from ai_response import get_ai_response
from media_player import play_song, play_video, stop_media
import app_launcher
from text_to_speech import speak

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

    # Direct arithmetic expressions
    embedded = command
    match = re.match(r'^(?:what is|calculate)\s+(.+)$', command)
    if match:
        embedded = match.group(1).strip()

    if re.fullmatch(r"[0-9\.\+\-\*\/\^\(\)\s]+", embedded):
        result = compute_math_expression(embedded)
        if result is not None:
            return f"The answer is {format_number(result)}"

    # Named operations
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
    """Parse and execute user commands"""
    command = command.lower().strip()

    greeting_triggers = [
        "hi", "hello", "hey", "hey sai", "hi sai", "good morning",
        "good afternoon", "good evening", "what's up", "whats up",
        "how are you", "how are you doing"
    ]

    if command in greeting_triggers or any(command.startswith(trigger + " ") for trigger in greeting_triggers):
        return get_ai_response(command, history=history)

    # Social media opening commands
    if "open whatsapp" in command:
        result = app_launcher.open_app("whatsapp")
        return result

    elif "open instagram" in command:
        result = app_launcher.open_app("instagram")
        return result

    elif "open facebook" in command:
        result = app_launcher.open_app("facebook")
        return result

    # Social media search commands
    elif "search instagram" in command or "instagram search" in command:
        # Extract search query
        query = command.replace("search instagram", "").replace("instagram search", "").strip()
        query = query.strip(' "\'')
        if query.startswith("for "):
            query = query[4:].strip()  # Remove "for " prefix
        if not query:
            return "What would you like to search for on Instagram?"
        result = app_launcher.search_social_media("instagram", query)
        return result

    elif "search facebook" in command or "facebook search" in command:
        # Extract search query
        query = command.replace("search facebook", "").replace("facebook search", "").strip()
        query = query.strip(' "\'')
        if query.startswith("for "):
            query = query[4:].strip()  # Remove "for " prefix
        if not query:
            return "What would you like to search for on Facebook?"
        result = app_launcher.search_social_media("facebook", query)
        return result

    elif "search whatsapp" in command or "whatsapp search" in command:
        # Extract search query
        query = command.replace("search whatsapp", "").replace("whatsapp search", "").strip()
        query = query.strip(' "\'')
        if query.startswith("for "):
            query = query[4:].strip()  # Remove "for " prefix
        result = app_launcher.search_social_media("whatsapp", query)
        return result

    # General search command (try to detect platform)
    elif command.startswith("search"):
        query = command[len("search"):].strip()
        query = query.strip(' "\'')
        if query.startswith("for "):
            query = query[4:].strip()

        if not query:
            return "Please tell me what you want to search for."

        # If the query begins with a known platform, route to social media search
        parts = query.split(" ", 1)
        if parts[0] in ["instagram", "facebook", "whatsapp"] and len(parts) > 1:
            return app_launcher.search_social_media(parts[0], parts[1].strip())

        return app_launcher.search_web(query)

    # Learning commands
    elif command.startswith("learn"):
        query = command[len("learn"):].strip()
        query = query.strip(' "\'')
        if query.startswith("about "):
            query = query[6:].strip()
        if not query:
            return "Please tell me what subject you want to learn."
        return app_launcher.play_youtube_lecture(query)

    # Math commands
    math_result = parse_math_command(command)
    if math_result is not None:
        return math_result

    # Media commands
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

    # App opening commands
    elif command.startswith("open "):
        app = command.replace("open", "").strip()
        result = app_launcher.open_app(app)
        return result

    # Default fallback: AI response for unrecognized commands
    else:
        response = get_ai_response(command, history=history)
        return response