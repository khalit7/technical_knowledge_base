#!/bin/bash
R=$(git -C "$(dirname "$0")" rev-parse --show-toplevel 2>/dev/null) && [ -x "$R/.venv/bin/python3" ] && PATH="$R/.venv/bin:$PATH"; export LC_ALL=en_US.UTF-8   # pin repo Python (3.12) and locale (glob order): page hashes depend on both
# Assemble ../index.html from parts/ (lesson 9 of the ML fundamentals course).
# HTML: 01_head, 02_css, 02_split, 03_op_css (the lesson's classes), 10_header, 20_read_a to _d and _z (Reading tab),
# 30_tab_adv_a to _e (Advanced: the Reading tab from before the course, with its ids), 35_tab_race (Optimiser race), 39_tab_more.
# page_text.py ($maths$, the code and its real output) runs on the header and the Reading parts only; the older parts pass through untouched.
# JS: the course's world drawings (MLW), then every *.js in parts/ in file-name order, each in its own <script>, the tab wiring (99_js_tabs.js) last.
# Generated parts: 22_js_op_data.js (compute.py page), 31_js_race_lr.js (checks/tune.mjs), 41_js_mem_data.js (recompute.py), 45_js_ns_0data.js (ns_data.py).
# 21_js_rd_common.js and 99_js_tabs.js are the course's (figures on more than one tab; a link to any id opens its tab).
# Links may be written {{text|url}} (url may be n:<notion id>, or #t-<tab> for a link to a tab); plain <a> tags pass through.
cd "$(dirname "$0")" || exit 1
P=parts
{ cat $P/01_head.html $P/02_css.html $P/02_split.html $P/03_op_css.html
  python3 -B page_text.py $P/10_header.html $P/20_read_*.html || touch ../failed
  cat $P/30_tab_adv_*.html $P/35_tab_race.html $P/39_tab_more.html
  echo '<div id="jsErr" hidden style="margin:12px 0;padding:10px 12px;border:1px solid #c2703a;border-radius:8px;font:13px/1.5 ui-monospace,Menlo,monospace;white-space:pre-wrap"></div>'
  cat $P/05z_errbox.js.html
  WD=../../src/world   # the course's shared drawings (MLW)
  echo "<script>/* world: world_draw.js */"; cat $WD/world_draw.js; echo '</script>'
  for f in $P/*.js; do [ "$(basename $f)" = 99_js_tabs.js ] && continue; echo "<script>/* $(basename $f) */"; cat "$f"; echo '</script>'; done
  echo "<script>/* 99_js_tabs.js */"; cat $P/99_js_tabs.js; echo '</script>'
  echo '</div></body></html>'; } | perl -CSD -pe '
s/\{\{([^|{}]+)\|([^{}]+)\}\}/my($t,$u)=($1,$2);if($u=~m{^#(t-[\w-]+)$}){"<a href=\"#\" data-tab=\"$1\">$t<\/a>"}else{$u=~s{^n:}{https:\/\/app.notion.com\/p\/};"<a href=\"$u\" target=\"_blank\" rel=\"noopener noreferrer\">$t<\/a>"}/ge;
' > ../index.html || exit 1
[ -f ../failed ] && { rm ../failed; echo 'page_text.py failed'; exit 1; }
if grep -q '{{' ../index.html; then echo "unexpanded link"; grep -o '{{[^}]*}}' ../index.html | head; fi
ED=$(printf '\342\200\224')  # the em-dash character, written as bytes so this file contains none
if grep -q "$ED" ../index.html; then echo "EM DASH FOUND"; grep -n -o ".\{30\}$ED.\{30\}" ../index.html | head; fi
wc -c ../index.html
