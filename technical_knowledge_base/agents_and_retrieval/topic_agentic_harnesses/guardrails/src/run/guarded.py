import os

ARGUMENTS = {"read_file": {"path"}, "edit_file": {"path", "old", "new"},
             "run_command": {"command"}}
FOLDER = "/work"                                      # the project's folder
THRESHOLD = 0.5                                       # far too low for finch, see section 5

def well_formed(name, args):                          # a check: schema
    return name in ARGUMENTS and set(args) == ARGUMENTS[name]

def inside(path):                                     # a check: path
    full = os.path.normpath(os.path.join(FOLDER, path))
    return full.startswith(FOLDER + "/")

def act(name, args):
    if not well_formed(name, args):                   # before the tool runs
        return "Error: no such tool, or wrong arguments."
    if "path" in args and not inside(args["path"]):
        return "Refused: this path is outside the project."
    result = TOOLS[name](**args)                      # the tool runs
    if score(result) >= THRESHOLD:                    # a filter, before the model reads it
        return "[Result held back by a filter. The tool did run.]"
    return result
