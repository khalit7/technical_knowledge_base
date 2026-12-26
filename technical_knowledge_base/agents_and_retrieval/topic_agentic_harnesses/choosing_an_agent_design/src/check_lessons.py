"""Every count of this page that comes from a lesson, searched on that lesson's built page (the newest state in this repository), and every link into a lesson checked against the ids there. Lessons that are not live are only listed.
usage, from anywhere: python3 -B check_lessons.py"""
import html, json, pathlib, re, sys
S = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(S)); from facts import ROWS, SAID
R = next(p for p in S.parents if (p / "pages.json").exists()); P = json.loads((R / "pages.json").read_text()); P = P["pages"] if isinstance(P, dict) else P; L = json.loads((S / "lessons.json").read_text())
def raw(l):
    d = L[l].get("draft")
    if d and (S / d).exists(): print("lesson", l, "read from the draft", d); return (S / d).read_text()
    p = next(p for p in P if (p.get("notion_id") or p.get("id") or "").replace("-", "") == L[l]["id"]); d = R / p["path"]; d = d if d.exists() else R.parent / p["path"]; return (d if d.suffix == ".html" else d / "index.html").read_text()
T, H, bad = {}, {}, 0
for l in L:
    if L[l]["live"]: H[l] = raw(l); T[l] = " ".join(html.unescape(re.sub(r"<[^>]+>", " ", re.sub(r"<(script|style)\b.*?</\1>", " ", H[l], flags=re.S))).split()); T[l] = re.sub(r" ([.,;:)%])", r"\1", T[l])
n = 0; N = json.loads((S / "waits.json").read_text())["W9A"]["n"]; SAID += [(9, f"two agents {N['OF']} {N['FIT']}"), (9, f"two agents, told the interface {N['OF2']} {N['FIT2']}")]
for l, rx in [(r[2], x) for r in ROWS for x in r[9]] + SAID:
    n += 1
    if not re.search(rx, T[str(l)]): bad += 1; print("NOT FOUND in lesson", l, ":", rx)
page = "".join(f.read_text() for f in sorted((S / "parts").glob("*.html"))) + (S / "waits.json").read_text() + "".join(f"[[L{r[2]}#{r[3]}]]" for r in ROWS); k = 0
for l, a in sorted(set(re.findall(r"\[\[L(\d+)#([\w-]+)", page))):
    if l not in H: print("waits: lesson", l, "#" + a); continue
    k += 1
    if f'id="{a}"' not in H[l]: bad += 1; print("NO SUCH PLACE", l, a)
print(n, "numbers,", k, "places in lessons; problems", bad); sys.exit(bool(bad))
