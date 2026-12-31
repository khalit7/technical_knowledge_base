"""Check that the built page carries exactly the recorded outputs and that every number written in the prose matches them.
1. window.CD.raw in ../index.html equals runs/out/*.txt byte for byte.
2. Every <b data-k="key">text</b> in the parts has text equal to CD.v[key] (the page also fills it from CD.v at load).
3. The kept values (their runs belong to lesson 14) equal what those runs, in ../../event_driven_io/src/runs/out, still say.
Usage: python3 check_embed.py   (exit 1 on any mismatch)"""
import json, pathlib, re, sys

HERE = pathlib.Path(__file__).parent
html = (HERE.parent / "index.html").read_text()
m = re.search(r"window\.CD=(\{.*?\});\n", html, re.S)
CD = json.loads(m.group(1))
bad = 0
for f in sorted((HERE / "runs/out").glob("*.txt")):
    if CD["raw"].get(f.stem) != f.read_text():
        print("raw output differs:", f.name); bad += 1
keys = 0
for p in sorted((HERE / "parts").glob("30_tab_adv_*.html")):
    for k, txt in re.findall(r'data-k="([^"]+)">([^<]*)<', p.read_text()):
        keys += 1
        if k not in CD["v"]:
            print(f"{p.name}: unknown key {k}"); bad += 1
        elif CD["v"][k] != txt:
            print(f"{p.name}: {k} written {txt!r}, recorded {CD['v'][k]!r}"); bad += 1
o = HERE.parents[1] / "event_driven_io/src/runs/out"
m = re.search(r"N 10000 .* poll_ns (\d+) epoll_ns (\d+)", (o / "evloop.txt").read_text())
c = [re.search(r"rss_added_MiB (\d+) vsz_MiB (\d+)", l).groups() for l in (o / "conns.txt").read_text().splitlines() if l.startswith("mode threads")]
mid = lambda i: str(sorted(int(x[i]) for x in c)[len(c) // 2])
want = {"ev.10000.epoll": m.group(2), "ev.10000.poll_us": str(round(int(m.group(1)) / 1000)), "cn.threads.rss_added": mid(0), "cn.threads.vsz": mid(1)}
for k, x in want.items():
    if CD["v"].get(k) != x:
        print(f"kept value {k}: {CD['v'].get(k)!r}, lesson 14's runs say {x!r}"); bad += 1
print(f"{len(CD['raw'])} raw outputs, {keys} numbers in prose checked, {bad} problems")
sys.exit(1 if bad else 0)
