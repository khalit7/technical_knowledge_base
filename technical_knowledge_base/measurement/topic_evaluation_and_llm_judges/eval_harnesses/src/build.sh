#!/bin/sh
R=$(git -C "$(dirname "$0")" rev-parse --show-toplevel 2>/dev/null) && [ -x "$R/.venv/bin/python3" ] && PATH="$R/.venv/bin:$PATH"; export LC_ALL=en_US.UTF-8   # pin repo Python (3.12) and locale (glob order): page hashes depend on both
# Assemble ../index.html from parts/ (run with bash). Lesson 2 of the evaluation course.
# HTML order: 01_head, 02_css (page styles and the buddy loader; closes head), 02_split (template), 10_header (title, tab bar),
#   20_read_*.html (the Reading tab, the lesson; byte order), then 3*_tab_*.html in byte order: 30_tab_adv_a..f (Advanced =
#   the old Reading tab, ids kept), 30_tab_same (GSM8K in every harness), 32_tab_logs (Inside a run log), 39_tab_more.
# JS: every *.js in parts/ in byte order, each in its own <script>; 99_js_tabs.js (the tab wiring) last.
#   21 RD helpers (serve the Reading and Advanced tabs), 22-29 the old page's data and figures (now on the Advanced tab),
#   25_js_s3 the 3D renderer, 40-49 the lesson's data (lesson2/make_data.py) and figures; before them all, the LLM training
#   course's world_draw.js (LTWD: token strips, sample cards, the word rule), included unchanged.
# Reading times are @@READ@@ and @@ADV@@ in 10_header.html, filled from reading_time.json (html_utils/audit_pages.mjs).
# Links: {{text|url}}: url n:<notion id> (a Notion page), #t-<tab> (switch tab), #rd-... or #eh-... (an anchor on this page),
#   or an external URL (new tab).
cd "$(dirname "$0")" || exit 1
P=parts
reads=$(ls $P/20_read_*.html 2>/dev/null | LC_ALL=C sort)
tabs=$(ls $P/3*_tab_*.html 2>/dev/null | LC_ALL=C sort)
js=$(ls $P/*.js 2>/dev/null | LC_ALL=C sort)
WD=../../../../models_and_training/topic_llm_training_and_post_training/src/world   # the running world's shared figures (LTWD), read only
{ cat $P/01_head.html $P/02_css.html $P/02_split.html $P/10_header.html
  for f in $reads; do cat "$f"; done
  for f in $tabs; do cat "$f"; done
  echo '<div id="jsErr" hidden style="margin:12px 0;padding:10px 12px;border:1px solid #c2703a;border-radius:8px;font:13px/1.5 ui-monospace,Menlo,monospace;white-space:pre-wrap"></div>'
  cat $P/05z_errbox.js.html
  echo "<script>/* world: world_draw.js */"; cat $WD/world_draw.js; echo '</script>'
  for f in $js; do [ "$(basename "$f")" = 99_js_tabs.js ] && continue; echo "<script>/* $(basename "$f") */"; cat "$f"; echo '</script>'; done
  echo "<script>/* 99_js_tabs.js */"; cat $P/99_js_tabs.js; echo '</script>'
  echo '</div></body></html>'; } | perl -CSD -pe '
s/\{\{([^|{}]+)\|([^{}]+)\}\}/my($t,$u)=($1,$2);if($u=~m{^#(t-[\w-]+)$}){"<a href=\"#\" data-tab=\"$1\">$t<\/a>"}elsif($u=~m{^#((?:rd|eh)-[\w-]+)$}){"<a href=\"#$1\">$t<\/a>"}else{$u=~s{^n:}{https:\/\/app.notion.com\/p\/};"<a href=\"$u\" target=\"_blank\" rel=\"noopener noreferrer\">$t<\/a>"}/ge;
' > ../index.html
python3 - <<'PY'
import json, os
s = open('../index.html').read()
t = json.load(open('reading_time.json')) if os.path.exists('reading_time.json') else {"read": "?", "adv": "?"}
s = s.replace('@@READ@@', t["read"]).replace('@@ADV@@', t["adv"])
open('../index.html', 'w').write(s)
PY
if grep -q '{{[^{}]*|[^{}]*}}' ../index.html; then echo "unexpanded link"; grep -o '{{[^{}]*|[^{}]*}}' ../index.html | head; fi
if grep -q '@@[A-Z]*@@' ../index.html; then echo "unfilled placeholder"; grep -o '@@[A-Z_]*@@' ../index.html | sort -u | head; fi
ED=$(printf '\342\200\224')  # the em-dash character, written as bytes so this file contains none
if grep -q "$ED" ../index.html; then echo "EM DASH FOUND"; grep -n -o ".\{30\}$ED.\{30\}" ../index.html | head; fi
wc -c ../index.html
