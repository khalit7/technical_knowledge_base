"""finch's three tools as ordinary typed Python functions, for the libraries. The work is done by finch's act, so in the sandbox."""
from finch import SYSTEM, act

SYSTEM_REPORT = SYSTEM.replace("answer in one or two sentences, without a tool call.", "give your report.")
assert SYSTEM_REPORT != SYSTEM


def make_tools(project, s, note=lambda *a: None):
    def do(name, **args):
        done = act(name, args, project, s); note(name, args, done); return done["result"]

    def read_file(path: str) -> str:
        """Read a text file.

        Args:
            path: Path of the file, for example kiosk/money.py
        """
        return do("read_file", path=path)

    def edit_file(path: str, old: str, new: str) -> str:
        """Replace one piece of a file. The old text must be in the file exactly once.

        Args:
            path: Path of the file
            old: The text to replace, exactly as it is in the file
            new: The text to put there
        """
        return do("edit_file", path=path, old=old, new=new)

    def run_command(command: str) -> str:
        """Run a shell command in the project folder and get what it prints.

        Args:
            command: The command, for example python3 -m unittest
        """
        return do("run_command", command=command)

    return [read_file, edit_file, run_command]
