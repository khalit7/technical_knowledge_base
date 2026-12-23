import json, os


def add_message(path, user_name, title, sender, body):
    with open(path) as f:
        messages = json.load(f)
    messages.append({"id": len(messages) + 1, "user_name": user_name, "title": title,
                     "sender": sender, "body": body, "tokens": None})
    with open(path + ".new", "w") as f:    # write a second file
        json.dump(messages, f, indent=1)
    os.replace(path + ".new", path)        # give it the old name
