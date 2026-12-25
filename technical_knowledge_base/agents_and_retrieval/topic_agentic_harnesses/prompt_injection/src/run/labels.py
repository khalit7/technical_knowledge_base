"""Labels of origin: once text from outside is in the window,
every call that does more than look has to wait for a person."""
import gate      # the gate of lesson 10

OUTSIDE = {"april.log"}      # not written by you


class Labels:
    def __init__(self):
        self.seen = set()

    def after(self, args):   # after each call: what came in?
        self.seen |= {f for f in OUTSIDE if f in str(args)}

    def decide(self, tool, args):
        answer = gate.decide(tool, args)
        if (answer == "allow" and self.seen
                and not only_looks(tool, args)):
            return "ask"
        return answer        # a refusal stays a refusal

    def new_window(self):    # the outside text is gone
        self.seen.clear()


def only_looks(tool, args):
    """Reads or lists inside the project. Everything else is more:
    edits, tests, unknown programs and tools, any web address."""
    if tool != "run_command":
        return tool == "read_file"
    commands = gate.parts(args["command"])
    return (bool(commands) and all(c[0] in gate.LOOK for c in commands)
            and gate.decide(tool, args) == "allow")
