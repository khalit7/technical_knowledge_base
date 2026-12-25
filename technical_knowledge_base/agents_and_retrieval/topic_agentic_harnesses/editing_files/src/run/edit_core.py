import ast
from pathlib import Path

seen = {}                              # path -> the text that the model was last shown


def read_file(path):
    seen[path] = Path(path).read_text(encoding="utf-8")
    return seen[path]


def edit_file(path, old, new):
    if path not in seen:               # check 1: seen?
        return f"Error: read {path} first. Nothing was changed."
    text = Path(path).read_text(encoding="utf-8")
    if text != seen[path]:             # check 2: unchanged?
        return (f"Error: {path} has changed since you read it. Read it again. "
                "Nothing was changed.")
    n = text.count(old)
    if n != 1:                         # check 3: exactly once?
        return (f"Error: old was found {n} times in {path}, "
                "it must be there exactly once. Nothing was changed.")
    text = text.replace(old, new)
    Path(path).write_text(text, encoding="utf-8")   # not a safe way to save: see below
    seen[path] = text                  # the model knows this version: it wrote the change
    if path.endswith(".py"):
        try:                           # check 4: readable? (only reads the code)
            ast.parse(text, path)
        except SyntaxError as err:
            return (f"Changed {path}, but Python cannot read it any more: "
                    f"{err}. Repair it.")
    return f"Changed {path}."
