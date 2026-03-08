from datetime import datetime, timedelta

def parse_since(since: str) -> timedelta:
    unit = since[-1]
    value = int(since[:-1])
    
    if unit == "m":
        return timedelta(minutes=value)
    elif unit == "h":
        return timedelta(hours=value)
    elif unit == "d":
        return timedelta(days=value)
    elif unit == "w":
        return timedelta(weeks=value)
    return timedelta(days=7)


def parse_window(window: str) -> int:
    unit = window[-1]
    value = int(window[:-1])
    
    if unit == "m":
        return value
    elif unit == "h":
        return value * 60
    return 10
