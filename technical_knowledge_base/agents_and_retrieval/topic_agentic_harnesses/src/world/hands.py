"""finch's hands. This file runs inside the sandbox, never outside: it reads one tool call as JSON and prints the result."""
import json, os, subprocess, sys


def read_file(path):
    return open(path, encoding="utf-8").read()


def write_file(path, content):
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    open(path, "w", encoding="utf-8").write(content)
    return f"Wrote {path}."


def edit_file(path, old, new):
    text = open(path, encoding="utf-8").read()
    if text.count(old) != 1:
        return f"Error: old was found {text.count(old)} times in {path}, it must be there exactly once. Nothing was changed."
    open(path, "w", encoding="utf-8").write(text.replace(old, new))
    return f"Changed {path}."


def run_command(command):
    done = subprocess.run(["sh", "-c", command], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL)
    return done.stdout.decode("utf-8", "replace") + f"[exit code {done.returncode}]"


if __name__ == "__main__":
    call = json.load(sys.stdin)
    try:
        print({"read_file": read_file, "write_file": write_file, "edit_file": edit_file, "run_command": run_command}[call["name"]](**call["args"]), end="")
    except Exception as err:
        print(f"Error: {type(err).__name__}: {err}", end="")
