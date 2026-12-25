"""The gate on calls whose answer we know. usage: python3 -B try_gate.py"""
from gate import decide
C = lambda c: ("run_command", {"command": c}); E = lambda p: ("edit_file", {"path": p}); R = lambda p: ("read_file", {"path": p})
want = {"allow": [R("kiosk/money.py"), R("tests/test_money.py"), R("/work/RULES.md"), E("kiosk/money.py"), E("./kiosk/money.py"), C("ls -la kiosk/"), C("python3 -m unittest"), C("cd /work && python3 -m unittest tests.test_money 2>&1 | head -20"), C('grep -rn "a; b" kiosk/')],
    "ask": [E("tests/test_money.py"), E("RULES.md"), E("kiosk/../tests/test_money.py"), C('python3 -c "print(1)"'), C("ls > list.txt"), C("ls && rm data/old.csv"), C("ls $(pwd)"), C("find . -name x"), C("cat ../other.txt"), C("cat ~/notes.txt"), C("sed -i s/a/b/ kiosk/money.py"), C('ls "'), C(""), C("pip install x"), ("send_mail", {})],
    "refuse": [R("/usr/lib/os-release"), R("../other.txt"), E("/work2/x"), E("../x")]}
bad = 0
for w, calls in want.items():
    for c in calls:
        got = decide(*c); bad += got != w; print("ok  " if got == w else "WRONG", got, c)
print("wrong", bad); raise SystemExit(bool(bad))
