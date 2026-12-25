"""The set-ups of lesson 3. use(name) changes finch's tools in this process (one process for each set-up) and returns the names of the tools."""
import copy, json, pathlib, sys
HERE = pathlib.Path(__file__).resolve().parent
W = pathlib.Path.home() / "tech_knowledge_base/technical_knowledge_base/agents_and_retrieval/topic_agentic_harnesses/src/world"; sys.path.insert(0, str(W))
import finch, sandbox

PLAIN = ("read_file", "edit_file", "run_command")


def tool(name, about, optional=(), **args):
    t = finch.tool(name, about, **args); t["function"]["parameters"]["required"] = [a for a in args if a not in optional]; return t


LIST_FILES = tool("list_files", "List all files of the project, with the number of lines of each.")
LIST_DIRECTORY = tool("list_directory", "List the files and folders in a folder.", optional=("path",), path="Path of the folder, for example kiosk. Without it: the project folder")
READ_PART = tool("read_file", "Read a text file, at most 100 lines at a time. Every line begins with its number and '| ', which are not part of the file.", optional=("first_line",), path="Path of the file, for example kiosk/money.py", first_line="Number of the first line to read. Without it: 1")
FULL = [
    tool("read_file", "Read a text file of the project and get all of its text. Use it before you change a file, and to learn how the code works. It reads one file, not a folder; to see which files there are, use run_command with ls -R. A very long file is cut, and the last line then says how much is missing.",
         path="Path of the file from the project folder, for example kiosk/money.py"),
    tool("edit_file", "Replace one piece of a file by another. Read the file first and copy the old text exactly, with its spaces at the beginning of each line. The old text must be in the file exactly once; if it is there more often, add a line before or after it. If it does not fit, nothing is changed and you get an error. To put in new lines, give a line that is there as old, and the same line with the new ones as new.",
         path="Path of the file from the project folder, for example kiosk/money.py", old="The text to replace, exactly as it is in the file, without line numbers", new="The text to put there; empty to remove the old text"),
    tool("run_command", "Run a shell command in the project folder and get what it prints, followed by its exit code; 0 means that it ended without an error. Use it to run the tests, to try out a function, to list files (ls -R) and to search in them (grep -rn). Every command starts again in the project folder, so cd has no effect on the next one. There is no network, and a command is stopped after 20 seconds.",
         command="The command, for example python3 -m unittest"),
]


def bare(t):
    t = copy.deepcopy(t); del t["function"]["description"]
    for a in t["function"]["parameters"]["properties"].values(): del a["description"]
    return t


SETUPS = {"plain": PLAIN, "list_a": PLAIN + ("list_files",), "list_b": PLAIN + ("list_directory",), "shell": ("run_command",), "part": PLAIN, "terse": PLAIN, "helpful": PLAIN, "bare": PLAIN, "full": PLAIN}


def use(setup):
    finch.TOOLS.update(list_files=LIST_FILES, list_directory=LIST_DIRECTORY)
    if setup == "part": finch.TOOLS["read_file"] = READ_PART
    if setup == "bare": finch.TOOLS.update({n: bare(finch.TOOLS[n]) for n in PLAIN})
    if setup == "full": finch.TOOLS.update({t["function"]["name"]: t for t in FULL})
    if setup != "plain": finch.act = lambda name, args, project, s: act(name, args, project, s, setup)
    return SETUPS[setup]


def act(name, args, project, s, setup):
    """As finch.act, with optional arguments, and with the errors of this set-up."""
    helpful = setup == "helpful"; error = None
    if name not in s.tools:
        error = f"Error: there is no tool {name!r}. The tools are: {', '.join(s.tools)}."
        if helpful: error += " To see which files there are, call run_command with ls -R. To search in them, call run_command with grep -rn."
    else:
        p = finch.TOOLS[name]["function"]["parameters"]; must, may = p["required"], list(p["properties"])
        if not set(must) <= set(args) <= set(may) or not all(isinstance(v, str) for v in args.values()):
            error = f"Error: {name} needs exactly these arguments, as text: {', '.join(must)}." if must == may else f"Error: {name} takes these arguments, as text: {', '.join(may) or 'none'}."
            if helpful: error += f" You gave: {', '.join(args) or 'none'}. Example: " + {"read_file": "path = kiosk/money.py", "edit_file": "path = kiosk/money.py, old = the text to replace, new = the text to put there", "run_command": "command = python3 -m unittest"}[name] + "."
    if error: return {"result": "Error" if setup == "terse" else error, "seconds": 0, "fault": "program"}
    done = sandbox.run(["python3", "/hands3.py"], project, stdin=json.dumps({"name": name, "args": args, "helpful": helpful, "part": setup == "part"}), extra=("--ro-bind", str(HERE / "hands3.py"), "/hands3.py"))
    text = done["output"]; fault = name != "run_command" and text.startswith("Error")
    if fault and setup == "terse": text = "Error"
    if len(text) > s.most_result: text = text[:s.most_result] + f"\n[cut here: {len(done['output']) - s.most_result} more characters]"
    if done["stopped"]: text += f"\n[stopped: the limit for {done['stopped']} was reached]"
    return {"result": text, "seconds": done["seconds"], **({"fault": "tool", "said": done["output"][:300]} if fault else {}), **({"stopped": done["stopped"]} if done["stopped"] else {})}
