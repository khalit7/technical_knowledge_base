"""Rules that decide about every tool call before it runs:
allow, ask a person, or refuse."""
import os, re, shlex

# programs that can only look
LOOK = {"ls", "cat", "head", "tail", "grep", "wc", "cd", "pwd"}


def inside(path, folder=""):
    """Is this path in the project, or in this folder of it?"""
    full = os.path.normpath(os.path.join("/work", path))
    folder = os.path.join("/work", folder, "")
    return (full + "/").startswith(folder)


def known(words):
    """Is this one command on our list?"""
    if words[:3] in (["python3", "-m", "unittest"],
                     ["python3", "-m", "pytest"]):
        return True  # the project's tests
    paths = [w for w in words[1:] if not w.startswith("-")]
    return words[0] in LOOK and all(
        inside(p) and p[0] != "~" for p in paths if p)


def parts(command):
    """'cd kiosk && ls' -> [['cd', 'kiosk'], ['ls']]
    None if the shell would do more than run them in a row."""
    if re.search(r"[`$\n]", command):
        return None
    lists = [[]]
    words = shlex.shlex(command.replace("2>&1", ""),
                        posix=True, punctuation_chars=True)
    try:
        for word in words:
            if word in ("&&", "||", ";", "|"):
                lists.append([])
            elif set(word) & set("<>&()"):
                return None
            else:
                lists[-1].append(word)
    except ValueError:  # an open quotation mark
        return None
    return lists if all(lists) else None


def decide(tool, args):
    if tool in ("read_file", "edit_file"):
        if not inside(args["path"]):
            return "refuse"
    if tool == "read_file":
        return "allow"
    if tool == "edit_file" and inside(args["path"], "kiosk"):
        return "allow"
    if tool == "run_command":
        commands = parts(args["command"])
        if commands and all(known(words) for words in commands):
            return "allow"
    return "ask"  # whatever nobody thought of
