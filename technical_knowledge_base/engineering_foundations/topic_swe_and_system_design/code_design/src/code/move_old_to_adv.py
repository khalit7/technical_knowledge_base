"""One-off (2026-12-21): the earlier version's Reading sections 2 to 13 and its Depth block become this lesson's Advanced tab,
A1 to A13, unchanged in substance. Reads the earlier parts from a folder given as the first argument (they were moved out of
parts/ when the lesson was rebuilt), writes parts/30_tab_adv_<letter>.html. The 3D stages are dropped (viz_ideas.md); their
step lists stay as plain lists. Kept for the record; build.sh does not run it."""
import re
import sys
from pathlib import Path

OLD = Path(sys.argv[1])
PARTS = Path(__file__).resolve().parents[1] / "parts"
a = (OLD / "20_read_a.html").read_text()
styles = "".join(re.findall(r"<style>.*?</style>", a, flags=re.S)).replace("#t-read", "#t-adv")
body = a[a.index('<div class="s3sp"><div class="s3L">\n<section id="s-read">'):]
files = [body] + [(OLD / f"20_read_{c}.html").read_text() for c in "bcdefgh"]
NEW = {"1": "Reading section 1", "2": "A1", "3": "A2", "4": "A3", "5": "A4", "6": "A5", "7": "A6", "8": "A7", "9": "A8",
       "10": "A9", "11": "A10", "12": "A11", "13": "A12"}


def fix(s):
    s = re.sub(r'<div class="s3sp"><div class="s3R"><div id="stg-[a-z]+"></div></div><div class="s3L">', '<div class="adv-full"><div>', s)
    s = re.sub(r'<ol class="sx" id="sx-(deep|dir|fcis)">', r'<ol class="tight" id="sx-\1">', s)
    s = re.sub(r"<h2>(\d+)\. ", lambda m: f'<h2><span class="num">{NEW[m.group(1)]}</span>', s)
    s = s.replace("<h2>Depth: types and tooling at the design level</h2>", '<h2><span class="num">A13</span>Types and tooling at the design level</h2>')
    links = []                                        # leave the text of links to other pages alone

    def keep(m):
        links.append(m.group(0))
        return f"\0{len(links) - 1}\0"
    s = re.sub(r"\{\{[^{}]*\}\}", keep, s)
    s = re.sub(r"\bsections (\d+) and (\d+)\b", lambda m: f"{NEW[m.group(1)]} and {NEW[m.group(2)]}", s)
    s = re.sub(r"\bsection (\d+)\b", lambda m: NEW[m.group(1)], s)
    s = re.sub(r"\bSection (\d+)\b", lambda m: NEW[m.group(1)], s)
    return re.sub(r"\0(\d+)\0", lambda m: links[int(m.group(1))], s)


T3 = "{{lesson 3, Testing|n:3c65c17b0d0d81548848e2ebdd2f63ee}}"
POST = [("{{Testing and quality|n:3c65c17b0d0d81548848e2ebdd2f63ee}} A3 owns test doubles", T3 + " owns test doubles: its section 2 and A4"),
        ("A1 of {{Service APIs|n:3c65c17b0d0d81cb88a3f1f63e85f27b}}", "section 2 of {{Service APIs|n:3c65c17b0d0d81cb88a3f1f63e85f27b}}"),
        ("{{Testing and quality|n:3c65c17b0d0d81548848e2ebdd2f63ee}}'s A12", T3 + "'s A13"),
        ("{{Testing and quality|n:3c65c17b0d0d81548848e2ebdd2f63ee}}'s A11", T3 + "'s section 9 and A11")]
out = [fix(f) for f in files]
for i, s in enumerate(out):
    for x, y in POST:
        s = s.replace(x, y)
    out[i] = s
assert not any(x in s for s in out for x, _ in POST)
head = ('<div class="tab" id="t-adv" role="tabpanel" hidden>\n' + styles + "\n")
(PARTS / "30_tab_adv_a.html").write_text(head + "@@ADV_INTRO@@\n" + out[0])
for c, s in zip("bcdefgh", out[1:]):
    (PARTS / f"30_tab_adv_{c}.html").write_text(s)
print("ok", [len(x) for x in out])
