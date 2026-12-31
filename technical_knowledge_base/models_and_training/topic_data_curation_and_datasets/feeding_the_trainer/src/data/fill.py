"""Fill [[key]] in the page (stdin to stdout) from data/facts.json (written by make_page_data.py). Values may themselves
contain [[key]] (the prose paragraphs of prose.json), so it fills again until none is left (at most 5 passes).
An unknown key, or a [[key]] still there after the passes, fails the build."""
import json, os, re, sys
F = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "facts.json")))
KEY = re.compile(r"\[\[([A-Za-z][A-Za-z0-9_]*)\]\]")
miss = set()
def rep(m):
    k = m.group(1)
    if k not in F: miss.add(k); return m.group(0)
    return str(F[k])
out = sys.stdin.read()
for _ in range(5):
    if not KEY.search(out): break
    out = KEY.sub(rep, out)
    if miss: sys.exit("fill: unknown keys " + ", ".join(sorted(miss)))
left = sorted(set(KEY.findall(out)))
if left: sys.exit("fill: keys left after 5 passes " + ", ".join(left))
sys.stdout.write(out)
