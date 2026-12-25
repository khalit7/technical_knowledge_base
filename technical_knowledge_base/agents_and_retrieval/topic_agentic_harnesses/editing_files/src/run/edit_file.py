import ast, os, shutil, tempfile
from pathlib import Path

seen = {}


def read_file(path):
    # new: as bytes. read_text would change the line endings of Windows
    seen[path] = Path(path).read_bytes().decode("utf-8")
    return seen[path]


def edit_file(path, old, new):
    if path not in seen:               # check 1
        return f"Error: read {path} first. Nothing was changed."
    # new: if path is only a link to a file, change that file and keep the link
    place = Path(path).resolve()
    text = place.read_bytes().decode("utf-8")
    if text != seen[path]:             # check 2
        return (f"Error: {path} has changed since you read it. Read it again. "
                "Nothing was changed.")
    # new: in a file from Windows, old and new get its line endings.
    # Otherwise old would not fit
    if "\r\n" in text:
        old, new = [t.replace("\r\n", "\n").replace("\n", "\r\n")
                    for t in (old, new)]
    n = text.count(old)
    if n != 1:                         # check 3
        return (f"Error: old was found {n} times in {path}, "
                "it must be there exactly once. Nothing was changed.")
    text = text.replace(old, new)
    # new: turn the text into bytes first. If that fails, no file is touched
    try:
        data = text.encode("utf-8")
    except UnicodeEncodeError as err:
        return f"Error: new cannot be saved: {err.reason}. Nothing was changed."
    # new: write a second file beside the old one.
    # If the disk is full, the old one is still whole
    with tempfile.NamedTemporaryFile(dir=place.parent, delete=False) as f:
        f.write(data)
    # new: give it the rights of the old file, for example "may be run"
    shutil.copymode(place, f.name)
    # new: put it in the place of the old one, in a single step
    os.replace(f.name, place)
    seen[path] = text
    if path.endswith(".py"):
        try:                           # check 4
            ast.parse(data, path)
        # new: ValueError, which some versions of Python raise for a null byte
        except (SyntaxError, ValueError) as err:
            return (f"Changed {path}, but Python cannot read it any more: "
                    f"{err}. Repair it.")
    return f"Changed {path}."
