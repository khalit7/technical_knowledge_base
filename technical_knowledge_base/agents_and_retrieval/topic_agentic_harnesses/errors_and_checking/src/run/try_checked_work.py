"""Runs the printed checked_work.py with a recorded try in the model's place. usage: python3 -B try_checked_work.py <main_test record> <all_test record>
`loop` gives back the recorded replies, `run_tests` the recorded outcome of the program's 46 tests at that moment. A stand-in for the messages checks that each output really went back."""
import json, pathlib, sys
b, a = [json.loads(pathlib.Path(p).read_text()) for p in sys.argv[1:3]]; stops = [b["begin"]] + a["ends"]["all"]; at = -1
def loop(messages):
    global at; at += 1; assert len(messages) == 2 + at and (at == 0 or messages[-1] == stops[at]["said"]), "the message is not the recorded one"
    return stops[at]["events"][-1]["text"]
def run_tests(): return stops[at]["state"]["old"], stops[at + 1]["said"].split("\n", 1)[1] if at + 1 < len(stops) else "(nothing recorded)"
g = {"STANDING_TEXT": "You are finch ...", "loop": loop, "run_tests": run_tests}; exec((pathlib.Path(__file__).parent / "checked_work.py").read_text(), g)
print(*g["checked_work"](b["text"]), sep="\n"); print("checks:", at + 1, " sent back:", at)
