import json


def add_message(path, user_name, title, sender, body):
    with open(path) as f:   # 1. read the whole file
        messages = json.load(f)
    # 2. append the new message
    messages.append({"id": len(messages) + 1, "user_name": user_name, "title": title,
                     "sender": sender, "body": body, "tokens": None})
    with open(path, "w") as f:   # 3. empty the file, write the whole list
        json.dump(messages, f, indent=1)
