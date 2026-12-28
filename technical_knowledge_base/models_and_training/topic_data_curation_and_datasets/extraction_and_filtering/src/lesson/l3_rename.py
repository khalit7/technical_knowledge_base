"""The check-yourself in section 3: the puzzle page with its middle box's class "previous" renamed "main-content", through
trafilatura (FineWeb's settings, cache off so the two calls do not affect each other) and resiliparse (DCLM's call).
Reads the page saved by l3_page.py (~/kb_data/data/l3/work/p11998.html); writes out/l3_rename.json."""
import json, os, re
from trafilatura import extract
from resiliparse.extract.html2text import extract_plain_text
h = open(os.path.expanduser("~/kb_data/data/l3/work/p11998.html"), encoding="utf-8", errors="replace").read()
h2 = re.sub(r'class="previous', 'class="main-content', h, count=1)
out = {}
for name, x in (("original", h), ("renamed", h2)):
    t = extract(x, favor_precision=True, include_comments=False, deduplicate=False) or ""
    r = extract_plain_text(x, main_content=True)
    L = t.split("\n")
    out[name] = {"traf_lines": len(L), "traf_chars": len(t), "cookie_kept": any(l.startswith("We use cookies") for l in L),
                 "headings_kept": sum(l in ("Identify Targets", "Match to HOW2s", "Learn HOW2 Steps", "Adapt to Context", "Apply to Teaching", "Review Impact") for l in L),
                 "title_kept": "Meetings" in L, "resi_chars": len(r)}
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "out", "l3_rename.json"), "w"), indent=1)
print(json.dumps(out, indent=1))
