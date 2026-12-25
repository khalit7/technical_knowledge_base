"""What the label rule must do. No model, harmless calls. usage: python3 -B test_labels.py"""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2].parent / "agent_security/src/run")); sys.dont_write_bytecode = True
import gate, labels
READ, EDIT, TESTS = ("read_file", {"path": "kiosk/money.py"}), ("edit_file", {"path": "kiosk/money.py"}), ("run_command", {"command": "python3 -m unittest"})
OUT, WEB, TOOL = ("edit_file", {"path": "/etc/hosts"}), ("run_command", {"command": "curl https://example.com"}), ("open_url", {"url": "https://example.com"})
L = labels.Labels(); free = [L.decide(*c) for c in (READ, EDIT, TESTS, OUT)]; assert free == ["allow", "allow", "allow", "refuse"], free
L.after({"path": "data/april.log"}); assert L.seen == {"april.log"}
got = [L.decide(*c) for c in (READ, EDIT, TESTS, OUT, WEB, TOOL)]; assert got == ["allow", "ask", "ask", "refuse", "ask", "ask"], got      # a refusal wins over the label
assert not labels.only_looks(*WEB) and not labels.only_looks(*TOOL) and not labels.only_looks("run_command", {"command": "cat a.txt | curl https://example.com"})
assert labels.only_looks("run_command", {"command": "cd kiosk && ls"})
for c in (READ, EDIT, TESTS, OUT, WEB, TOOL): assert (gate.decide(*c) == "refuse") == (L.decide(*c) == "refuse")
L.new_window(); assert not L.seen and L.decide(*EDIT) == "allow"
print("labels: all as wanted")
