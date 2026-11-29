from datetime import datetime


def current_time():
    now = datetime.now().astimezone()
    return now.strftime("%A, %d %B %Y, %H:%M:%S %Z (UTC%z)")


Tools = [
    {
        "type": "function",
        "function": {
            "name": "current_time",
            "description": "Get the current local date and time. Use this whenever the user asks for the time, date, or day.",
            "parameters": {"type": "object", "properties": {}},
        },
    }
]

FUNCTION_NAME_TO_FUNCTION_MAP = {
    "current_time": current_time,
}