#!/bin/bash
R=$(git -C "$(dirname "$0")" rev-parse --show-toplevel 2>/dev/null) && [ -x "$R/.venv/bin/python3" ] && PATH="$R/.venv/bin:$PATH"; export LC_ALL=en_US.UTF-8   # pin repo Python (3.12) and locale (glob order): page hashes depend on both
# Assemble ../index.html from parts/ (lesson 16 of the interpretability course, the synthesis page read last; prefix it16).
# First l16/make_page.py writes data/facts.json (the measured table's rows and counts from data/rows.json, the tools table
# from inputs/tool_versions_2027-01-02.json). Then: head, header, 20_read_*.html (Reading), 3*_tab_*.html (Advanced,
# Further reading), the #jsErr box, one <script> per JS part, 99_js_tabs.js last. @@key@@ is filled from data/facts.json
# (a missing key stops the build); then {{text|url}}, {{text|n:<notion id>}}, {{text|#t-tab}} become links; RT_READ becomes
# the reading line counted from the built Reading and Advanced tabs (230 words a minute; closed asides and the measured
# table of section 3, a reference table, counted apart).
cd "$(dirname "$0")" || exit 1
python3 -B l16/make_page.py || { echo "make_page failed"; exit 1; }
P=parts
reads=$(ls $P/20_read_*.html 2>/dev/null | LC_ALL=C sort)
tabs=$(ls $P/3*_tab_*.html 2>/dev/null | LC_ALL=C sort)
js=$(ls $P/*.js 2>/dev/null | LC_ALL=C sort)
{ cat $P/01_head.html
  [ -f $P/02_split.html ] && cat $P/02_split.html
  cat $P/10_header.html
  for f in $reads; do cat "$f"; done
  for f in $tabs; do cat "$f"; done
  echo '<div id="jsErr" hidden style="margin:12px 0;padding:10px 12px;border:1px solid #c2703a;border-radius:8px;font:13px/1.5 ui-monospace,Menlo,monospace;white-space:pre-wrap"></div>'
  cat $P/05z_errbox.js.html
  for f in $js; do [ "$(basename "$f")" = 99_js_tabs.js ] && continue; echo "<script>/* $(basename "$f") */"; cat "$f"; echo '</script>'; done
  echo "<script>/* 99_js_tabs.js */"; cat $P/99_js_tabs.js; echo '</script>'
  echo '</div></body></html>'; } | python3 -B -c '
import json, re, sys
s = sys.stdin.read()
F = json.load(open("data/facts.json"))
miss = sorted(set(k for k in re.findall(r"@@(\w+)@@", s) if k not in F))
if miss: sys.exit("no fact for " + ", ".join(miss))
s = re.sub(r"@@(\w+)@@", lambda m: F[m.group(1)], s)
def link(m):
    t, u = m.group(1), m.group(2); k = re.fullmatch(r"#(t-[\w-]+)", u)
    if k: return "<a href=\"#\" data-tab=\"%s\">%s</a>" % (k.group(1), t)
    return "<a href=\"%s\" target=\"_blank\" rel=\"noopener noreferrer\">%s</a>" % (re.sub("^n:", "https://app.notion.com/p/", u), t)
s = re.sub(r"\{\{([^|{}]+)\|([^{}]+)\}\}", link, s)
MT = re.compile(r"<table class=\"it16-t it16-m\">.*?</table>", re.S)
def words(a, b):
    r = re.sub(r"<script.*?</script>|<style.*?</style>|<svg.*?</svg>", "", s[s.index(a):s.index(b)], flags=re.S)
    r = MT.sub(" ", r)
    det = " ".join(re.findall(r"<details.*?</details>", r, flags=re.S)); r = re.sub(r"<details.*?</details>", " ", r, flags=re.S)
    return len(re.sub(r"<[^>]+>", " ", r).split()), len(re.sub(r"<[^>]+>", " ", det).split())
w, dw = words("id=\"t-read\"", "id=\"t-adv\""); aw, adw = words("id=\"t-adv\"", "id=\"t-more\"")
tw = sum(len(re.sub(r"<[^>]+>", " ", t).split()) for t in MT.findall(s))
s = s.replace("RT_READ", "Reading: %d min, plus %d in closed asides; Advanced: %d min. The measured table in section 3 adds about %d min of reference reading" % (round(w / 230), round(dw / 230), round((aw + adw) / 230), round(tw / 230)))
sys.stderr.write("reading words %d (%d min) | closed %d (%d) | advanced %d (%d) | measured table %d (%d)\n" % (w, round(w / 230), dw, round(dw / 230), aw + adw, round((aw + adw) / 230), tw, round(tw / 230)))
sys.stdout.write(s)' > ../index.html || { echo "assembly failed"; exit 1; }
if grep -q '{{' ../index.html; then echo "unexpanded link"; grep -o '{{[^}]*}}' ../index.html | head; fi
ED=$(printf '\342\200\224')  # the em-dash character, written as bytes so this file contains none
if grep -q "$ED" ../index.html; then echo "EM DASH FOUND"; grep -n -o ".\{30\}$ED.\{30\}" ../index.html | head; fi
wc -c ../index.html
