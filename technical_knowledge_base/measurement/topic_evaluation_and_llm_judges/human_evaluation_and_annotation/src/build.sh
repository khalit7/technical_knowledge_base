#!/bin/sh
R=$(git -C "$(dirname "$0")" rev-parse --show-toplevel 2>/dev/null) && [ -x "$R/.venv/bin/python3" ] && PATH="$R/.venv/bin:$PATH"; export LC_ALL=en_US.UTF-8   # pin repo Python (3.12) and locale (glob order): page hashes depend on both
# Assemble ../index.html from parts/ (run with bash). Lesson 5 of the evaluation course.
# HTML: 01_head, 02_style, 02_split (the split layout, skill template), 10_header (title and tab bar), 20_read_*.html (the Reading
#   tab, the lesson), 3*_tab_*.html (30_tab_adv_*: Advanced = the old Reading tab, ids kept; 39_tab_more: Further reading), byte order.
# JS: window.HE from inputs/ (agree.json, audit.json, northcutt.json), then every *.js in parts/ in byte order, each in its own
#   <script>: 21 statistics (HES) and RD helpers, 22 lesson data (lesson5/make_data.py), 23 lesson figures, 24 and 25 figures and
#   widgets, 25_js_s3 the 3D renderer S3 v2, 31 and 32 the Advanced labs, 33 and 34 the 3D scenes; 99_js_tabs.js last.
# The header's reading times are @@READ@@ and @@ADV@@, filled from reading_time.json (html_utils/audit_pages.mjs).
# Links: {{text|url}} becomes an external link (new tab); url may be n:<notion id> (a Notion page) or #t-<tab> (a tab of this page).
cd "$(dirname "$0")" || exit 1
P=parts
reads=$(ls $P/20_read_*.html | LC_ALL=C sort)
tabs=$(ls $P/3*_tab_*.html | LC_ALL=C sort)
js=$(ls $P/*.js | LC_ALL=C sort)
{ cat $P/01_head.html $P/02_style.html $P/02_split.html $P/10_header.html
  for f in $reads; do cat "$f"; done
  for f in $tabs; do cat "$f"; done
  echo '<div id="jsErr" hidden style="margin:12px 0;padding:10px 12px;border:1px solid #c2703a;border-radius:8px;font:13px/1.5 ui-monospace,Menlo,monospace;white-space:pre-wrap"></div>'
  cat $P/05z_errbox.js.html
  printf '<script>/* data: inputs/agree.json, audit.json, northcutt.json */window.HE={agree:'; cat inputs/agree.json
  printf ',audit:'; cat inputs/audit.json; printf ',nc:'; cat inputs/northcutt.json; echo '};</script>'
  for f in $js; do [ "$(basename "$f")" = 99_js_tabs.js ] && continue; echo "<script>/* $(basename "$f") */"; cat "$f"; echo '</script>'; done
  echo "<script>/* 99_js_tabs.js */"; cat $P/99_js_tabs.js; echo '</script>'
  echo '</div></body></html>'; } | perl -CSD -pe '
s/\{\{([^|{}]+)\|([^{}]+)\}\}/my($t,$u)=($1,$2);if($u=~m{^#(t-[\w-]+)$}){"<a href=\"#\" data-tab=\"$1\">$t<\/a>"}else{$u=~s{^n:}{https:\/\/app.notion.com\/p\/};"<a href=\"$u\" target=\"_blank\" rel=\"noopener noreferrer\">$t<\/a>"}/ge;
' > ../index.html
python3 - <<'PY'
import json, os
s = open('../index.html').read()
t = json.load(open('reading_time.json')) if os.path.exists('reading_time.json') else {"read": "?", "adv": "?"}
s = s.replace('@@READ@@', t["read"]).replace('@@ADV@@', t["adv"])
open('../index.html', 'w').write(s)
PY
if grep -q '{{' ../index.html; then echo "unexpanded link"; grep -o '{{[^}]*}}' ../index.html | head; fi
if grep -q '@@' ../index.html; then echo "unfilled placeholder"; grep -o '@@[A-Z_]*@@' ../index.html | sort -u | head; fi
ED=$(printf '\342\200\224')  # the em-dash character, written as bytes so this file contains none
if grep -q "$ED" ../index.html; then echo "EM DASH FOUND"; grep -n -o ".\{30\}$ED.\{30\}" ../index.html | head; fi
wc -c ../index.html
