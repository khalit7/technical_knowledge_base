#!/bin/sh
R=$(git -C "$(dirname "$0")" rev-parse --show-toplevel 2>/dev/null) && [ -x "$R/.venv/bin/python3" ] && PATH="$R/.venv/bin:$PATH"; export LC_ALL=en_US.UTF-8   # pin repo Python (3.12) and locale (glob order): page hashes depend on both
# Assemble ../index.html from parts/ (run with bash). The evaluation course's page read last: Designing an eval (a reference).
# HTML order: 01_head, 02_split, 10_header, 20_read_*.html (the Reading tab; byte order), then 3*_tab_*.html
#   (Advanced = the course root's old map, moved here; Judge atlas, moved here; Further reading).
# JS: every *.js in parts/ in byte order, each in its own <script>; 99_js_tabs.js (the tab wiring) last.
# Data: parts/22_js_de_data.js is written by mk_numbers.py from the lessons' recorded outputs (no run is made here);
#   parts/33_js_judges_a.js by judges/mk_judges.py.
# The header's reading times are @@READ@@ and @@ADV@@, filled from reading_time.json (html_utils/audit_pages.mjs).
# Links: [[L7]] becomes a lesson badge linking lesson 7's Notion page; {{text|url}} an external link (new tab),
#   url may be n:<notion id> (a Notion page) or #t-<tab> (switches tab).
cd "$(dirname "$0")" || exit 1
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
  echo '</body></html>'; } | perl -CSD -pe '
BEGIN{%L=(0=>"3c65c17b0d0d8181b351e1b8fc6a1546",1=>"3ef5c17b0d0d8187a7b4e5b4ec4a546d",2=>"3c65c17b0d0d81ea9cd5eb65795ff5c9",3=>"43f5c17b0d0d81948af9cbc89e46de87",4=>"43f5c17b0d0d81e5ac0fd512f0e8081a",5=>"3ef5c17b0d0d819485bcc54a45d49420",6=>"3c65c17b0d0d810ba2a2ecc08c4c233b",7=>"43f5c17b0d0d817eaa06d416519f38e9",8=>"43f5c17b0d0d816c8155f358e715cbc0",9=>"43f5c17b0d0d81108f27fa3c5cdffe8d",10=>"3ef5c17b0d0d81fdbabaf3582bff37f2",11=>"3ef5c17b0d0d8194a914d1843ee26f13",12=>"3c65c17b0d0d81b39ad9e96193d21adc")}
s/\[\[L(\d+)\]\]/"<a class=\"ls\" href=\"https:\/\/app.notion.com\/p\/$L{$1}\" target=\"_blank\" rel=\"noopener noreferrer\" title=\"lesson $1\">L$1<\/a>"/ge;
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
if grep -q '\[\[L' ../index.html; then echo "unexpanded badge"; grep -o '\[\[L[^]]*\]\]' ../index.html | head; fi
if grep -q '@@' ../index.html; then echo "unfilled placeholder"; grep -o '@@[A-Z_]*@@' ../index.html | sort -u | head; fi
ED=$(printf '\342\200\224')  # the em-dash character, written as bytes so this file contains none
if grep -q "$ED" ../index.html; then echo "EM DASH FOUND"; grep -n -o ".\{30\}$ED.\{30\}" ../index.html | head; fi
wc -c ../index.html
