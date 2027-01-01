#!/bin/bash
R=$(git -C "$(dirname "$0")" rev-parse --show-toplevel 2>/dev/null) && [ -x "$R/.venv/bin/python3" ] && PATH="$R/.venv/bin:$PATH"; export LC_ALL=en_US.UTF-8   # pin repo Python (3.12) and locale (glob order): page hashes depend on both
# Assemble ../index.html from parts/ (lesson 20 of the data curation course, the synthesis page read last; page prefix rc).
# HTML: 01_head (template), 02_split (template), 03_rc_css (this page), 04_old_css (styles of the copied older sections and tabs),
# 10_header, 20_read_*.html (Reading), 3*_tab_*.html (30 Advanced, 36 Tool map, 37 Corpus comparer, 38 What to train on,
# 39 Further reading). JS: every *.js in parts/ in byte order, each in its own <script>, 99_js_tabs.js last.
# Data: lesson/make_l20.py writes data/facts.json (every @@key@@) and parts/26_js_rc_data.js from data/runs.json
# (lesson/collect.py), data/steps.json and data/prose.json.
# Links: [[L5]] = "lesson 5" linked to its Notion page; [[L5:t]] = "lesson 5, <i>its title</i>"; [[L5|text]] = text linked;
# a lesson with no page yet prints as plain text. {{text|url}}, {{text|n:<notion id>}}, {{text|#t-<tab>}} as in the template.
cd "$(dirname "$0")" || exit 1
P=parts
python3 -B lesson/make_l20.py >/dev/null || { echo "make_l20 failed"; exit 1; }
reads=$(ls $P/20_read_*.html | LC_ALL=C sort); tabs=$(ls $P/3*_tab_*.html | LC_ALL=C sort); js=$(ls $P/*.js | LC_ALL=C sort)
{ cat $P/01_head.html $P/02_split.html $P/03_rc_css.html $P/04_old_css.html $P/10_header.html
  for f in $reads; do cat "$f"; done
  for f in $tabs; do cat "$f"; done
  echo '<div id="jsErr" hidden style="margin:12px 0;padding:10px 12px;border:1px solid #c2703a;border-radius:8px;font:13px/1.5 ui-monospace,Menlo,monospace;white-space:pre-wrap"></div>'
  cat $P/05z_errbox.js.html
  for f in $js; do [ "$(basename "$f")" = 99_js_tabs.js ] && continue; echo "<script>/* $(basename "$f") */"; cat "$f"; echo '</script>'; done
  echo "<script>/* 99_js_tabs.js */"; cat $P/99_js_tabs.js; echo '</script>'
  echo '</div></body></html>'; } | python3 -B -c '
import json, re, sys, html
s = sys.stdin.read()
F = json.load(open("data/facts.json")); L = json.load(open("data/lessons.json"))
s = re.sub(r"@@([A-Za-z0-9_]+)@@", lambda m: F.get(m[1], m[0]), s)
def les(m):
    n, mode, text = m[1], m[2], m[3]; nid, title = L[n]
    t = text if text else ("lesson %s, <i>%s</i>" % (n, html.escape(title)) if mode == ":t" else "lesson " + n)
    if not nid: return t if text or mode == ":t" else "lesson %s (<i>%s</i>, not published yet)" % (n, html.escape(title))
    return "<a class=\"ls\" href=\"https://app.notion.com/p/%s\" target=\"_blank\" rel=\"noopener noreferrer\">%s</a>" % (nid, t)
s = re.sub(r"\[\[L(\d+)(:t)?(?:\|([^\]]+))?\]\]", les, s)
def link(m):
    t, u = m[1], m[2]; k = re.fullmatch(r"#(t-[\w-]+)", u)
    if k: return "<a href=\"#\" data-tab=\"%s\">%s</a>" % (k[1], t)
    return "<a href=\"%s\" target=\"_blank\" rel=\"noopener noreferrer\">%s</a>" % (re.sub("^n:", "https://app.notion.com/p/", u), t)
s = re.sub(r"\{\{([^|{}]+)\|([^{}]+)\}\}", link, s)
sys.stdout.write(s)' > ../index.html
if grep -q '{{' ../index.html; then echo "unexpanded link"; grep -o '{{[^}]*}}' ../index.html | head; fi
if grep -q '\[\[L' ../index.html; then echo "unexpanded lesson link"; grep -o '\[\[L[^]]*\]\]' ../index.html | head; fi
if grep -q '@@[A-Za-z0-9_]*@@' ../index.html; then echo "UNFILLED FACT"; grep -o '@@[A-Za-z0-9_]*@@' ../index.html | sort | uniq -c; fi
if grep -q 'PENDING(' ../index.html; then echo "PENDING:"; grep -o 'PENDING([A-Za-z0-9_ ]*)' ../index.html | sort | uniq -c; fi
ED=$(printf '\342\200\224')  # the em-dash character, written as bytes so this file contains none
if grep -q "$ED" ../index.html; then echo "EM DASH FOUND"; grep -n -o ".\{30\}$ED.\{30\}" ../index.html | head; fi
wc -c ../index.html
