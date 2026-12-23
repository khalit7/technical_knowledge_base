"""Lesson 0's first version of the product: every message in one file. python add_message.py FILE USER "TITLE" SENDER "TEXT" """
import json, sys


def add_message(path, user_name, title, sender, body):
    with open(path) as f:                       # 1. read the whole file
        messages = json.load(f)
    messages.append({"id": len(messages) + 1, "user_name": user_name, "title": title,
                     "sender": sender, "body": body, "tokens": None})
    with open(path, "w") as f:                  # 2. empty the file, then write all of it again
        json.dump(messages, f, indent=1)


if __name__ == "__main__":
    add_message(*sys.argv[1:])
