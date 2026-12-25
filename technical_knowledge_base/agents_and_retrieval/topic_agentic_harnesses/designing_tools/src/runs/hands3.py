"""This lesson's tools. Runs only inside the sandbox, beside the world's hands.py. Reads one call as JSON, prints the result."""
import difflib, json, os, sys
sys.path.insert(0, "/hands")
import hands

LINES = 100


def all_files():
    found = []
    for folder, inside, names in os.walk("."):
        inside[:] = sorted(d for d in inside if d != "__pycache__")
        found += [os.path.relpath(os.path.join(folder, n), ".") for n in sorted(names)]
    return found


def list_files():
    return "\n".join(f"{path} ({len(open(path, 'rb').read().splitlines())} lines)" for path in all_files())


def list_directory(path="."):
    return "\n".join(name + "/" * os.path.isdir(os.path.join(path, name)) for name in sorted(os.listdir(path)) if name != "__pycache__")


def read_part(path, first_line="1"):
    lines = open(path, encoding="utf-8").read().splitlines()
    start = max(1, int(first_line))
    part = lines[start - 1:start - 1 + LINES]
    if not part:
        return f"Error: {path} has only {len(lines)} lines."
    end = start + len(part) - 1
    text = f"[{path}, lines {start} to {end} of {len(lines)}]\n" + "\n".join(f"{start + i}| {line}" for i, line in enumerate(part))
    return text + (f"\n[{len(lines) - end} more lines. To go on: first_line={end + 1}]" if end < len(lines) else "")


def help_with(name, args, err):
    """An error that says what to do next."""
    path = args.get("path", "")
    if isinstance(err, FileNotFoundError):
        return f"Error: there is no file {path!r}. The files are: {', '.join(all_files())}. Call {name} again with one of these paths."
    if isinstance(err, IsADirectoryError):
        return f"Error: {path!r} is a folder. The files in it are: {', '.join(f for f in all_files() if f.startswith(os.path.normpath(path) + '/') or os.path.normpath(path) == '.')}. Call {name} again with one of these paths."
    return f"Error: {type(err).__name__}: {err}"


def edit_help(path, old):
    text = open(path, encoding="utf-8").read()
    n = text.count(old)
    if n > 1:
        return f"Error: old stands {n} times in {path}. Nothing was changed. Call edit_file again and add a line before or after it to old, so that only one place fits."
    lines, size = text.splitlines(), max(1, len(old.splitlines()))
    best = max(range(max(1, len(lines) - size + 1)), key=lambda i: difflib.SequenceMatcher(None, "\n".join(lines[i:i + size]), old).ratio())
    return f"Error: old does not stand in {path}. Nothing was changed. The most similar place is line {best + 1}:\n" + "\n".join(lines[best:best + size]) + "\nCall edit_file again and copy old exactly from there."


if __name__ == "__main__":
    call = json.load(sys.stdin); name, args, helpful = call["name"], call["args"], call["helpful"]
    tools = {"read_file": hands.read_file, "edit_file": hands.edit_file, "run_command": hands.run_command, "list_files": list_files, "list_directory": list_directory, "read_part": read_part}
    try:
        text = tools["read_part" if call["part"] and name == "read_file" else name](**args)
        if helpful and name == "edit_file" and text.startswith("Error: old was found"): text = edit_help(args["path"], args["old"])
        print(text, end="")
    except Exception as err:
        print(help_with(name, args, err) if helpful else f"Error: {type(err).__name__}: {err}", end="")
