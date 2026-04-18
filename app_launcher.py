import subprocess
import os
import webbrowser
import time
import re
import urllib.parse
import urllib.request

def open_app(app_name):
    try:
        app_name = app_name.lower().strip()

        if app_name == "notepad":
            subprocess.run(["notepad.exe"])
            return "Opened Notepad"
        elif app_name == "calculator" or app_name == "calc":
            subprocess.run(["calc.exe"])
            return "Opened Calculator"
        elif app_name == "browser" or app_name == "chrome":
            os.startfile("C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe")
            return "Opened Chrome"
        elif app_name == "whatsapp":
            webbrowser.open("https://web.whatsapp.com")
            return "Opened WhatsApp Web"
        elif app_name == "instagram":
            webbrowser.open("https://www.instagram.com")
            return "Opened Instagram"
        elif app_name == "facebook":
            webbrowser.open("https://www.facebook.com")
            return "Opened Facebook"
        else:
            # Try to open as executable
            try:
                subprocess.run([app_name])
                return f"Opened {app_name}"
            except:
                return f"Couldn't find application: {app_name}"
    except Exception as e:
        return f"Error opening {app_name}: {str(e)}"

def search_social_media(platform, query):
    """Search for a topic on social media platforms"""
    try:
        query = query.strip()
        if not query:
            return "Please specify what to search for"

        if platform.lower() == "instagram":
            # Instagram search URL
            search_url = f"https://www.instagram.com/explore/search/keyword/?q={query.replace(' ', '%20')}"
            webbrowser.open(search_url)
            return f"Searching Instagram for: {query}"

        elif platform.lower() == "facebook":
            # Facebook search URL
            search_url = f"https://www.facebook.com/search/top/?q={query.replace(' ', '%20')}"
            webbrowser.open(search_url)
            return f"Searching Facebook for: {query}"

        elif platform.lower() == "whatsapp":
            # WhatsApp doesn't have a direct search URL, just open WhatsApp
            webbrowser.open("https://web.whatsapp.com")
            return f"Opened WhatsApp Web. You can search for contacts or groups manually."

        else:
            return f"Unsupported platform: {platform}"

    except Exception as e:
        return f"Error searching {platform}: {str(e)}"


def play_youtube(query):
    """Search YouTube for a song and play the first result."""
    try:
        query = query.strip()
        if not query:
            return "Please tell me which song or video to play."

        search_query = urllib.parse.quote_plus(query)
        search_url = f"https://www.youtube.com/results?search_query={search_query}"

        try:
            html = urllib.request.urlopen(search_url, timeout=10).read().decode("utf-8", errors="ignore")
            match = re.search(r'"videoId":"([^"]+)"', html)
            if match:
                video_id = match.group(1)
                video_url = f"https://www.youtube.com/watch?v={video_id}"
                webbrowser.open(video_url)
                return f"Playing {query} on YouTube"
        except Exception:
            pass

        webbrowser.open(search_url)
        return f"Searching YouTube for: {query}"
    except Exception as e:
        return f"Error playing YouTube video: {str(e)}"


def play_youtube_lecture(query):
    """Search YouTube for lecture videos on the given subject."""
    topic = query.strip()
    if not topic:
        return "Please tell me what subject you want to learn."
    return play_youtube(f"{topic} lecture")


def search_web(query):
    """Perform a generic web search for the given topic."""
    try:
        query = query.strip()
        if not query:
            return "Please tell me what you want to search for."

        search_url = f"https://www.google.com/search?q={query.replace(' ', '+')}"
        webbrowser.open(search_url)
        return f"Searching the web for: {query}"
    except Exception as e:
        return f"Error performing web search: {str(e)}"