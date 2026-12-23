import json


def show_chat(path, user_name, title):
    with open(path) as f:
        messages = json.load(f)       # the whole file, every time
    return [m for m in messages
            if m["user_name"] == user_name and m["title"] == title]
