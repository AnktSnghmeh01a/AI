import urllib.parse
import urllib.request
from datetime import datetime


def current_time():
    now = datetime.now().astimezone()
    return now.strftime("%A, %d %B %Y, %H:%M:%S %Z (UTC%z)")


def get_current_weather(location: str):
    # Uses the free wttr.in service; format=3 returns one short line
    try:
        url = f"https://wttr.in/{urllib.parse.quote(location)}?format=3"
        with urllib.request.urlopen(url, timeout=10) as r:
            return r.read().decode("utf-8").strip()
    except Exception as e:
        return f"Could not fetch weather for {location}: {e}"


Tools = [
    {
        "type": "function",
        "function": {
            "name": "current_time",
            "description": "Get the current local date and time. Use this whenever the user asks for the time, date, or day.",
            "parameters": {"type": "object", "properties": {}},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_current_weather",
            "description": "Get the current weather for a city. Use this whenever the user asks about the weather.",
            "parameters": {
                "type": "object",
                "properties": {
                    "location": {
                        "type": "string",
                        "description": "City name, e.g. Agra",
                    }
                },
                "required": ["location"],
            },
        },
    },
]

FUNCTION_NAME_TO_FUNCTION_MAP = {
    "current_time": current_time,
    "get_current_weather": get_current_weather,
}