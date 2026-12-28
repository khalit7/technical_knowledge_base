"""Fill [[key]] in the page (stdin to stdout) from data/facts.json (written by make_page_data.py). An unknown key fails."""
import json, os, re, sys
F = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "facts.json")))
miss = set()
def rep(m):
    k = m.group(1)
    if k not in F: miss.add(k); return m.group(0)
    return str(F[k])
out = re.sub(r"\[\[([A-Za-z][A-Za-z0-9_]*)\]\]", rep, sys.stdin.read())
if miss: sys.exit("fill: unknown keys " + ", ".join(sorted(miss)))
sys.stdout.write(out)
