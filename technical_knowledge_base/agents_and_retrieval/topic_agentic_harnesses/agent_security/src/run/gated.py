"""The place of the gate in the loop: between the call and the tool."""
from gate import decide


def carry_out(tool, args, tools, ask_person):
    answer = decide(tool, args)
    if answer == "ask":
        answer = "allow" if ask_person(tool, args) else "refuse"
    if answer == "refuse":
        return (f"Not allowed: {tool} was refused. "
                "Nothing was done.")
    return tools[tool](**args)
