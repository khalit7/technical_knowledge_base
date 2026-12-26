#!/bin/bash
R=$(git -C "$(dirname "$0")" rev-parse --show-toplevel 2>/dev/null) && [ -x "$R/.venv/bin/python3" ] && PATH="$R/.venv/bin:$PATH"; export LC_ALL=en_US.UTF-8   # pin repo Python (3.12) and locale (glob order): page hashes depend on both
# Assemble ../index.html from parts/ (the template's scheme). This page adds: 03_h22_css.html, the course's world_draw.js, and lesson22/fill.py, which
# writes 40_js_h22_data.js from the runs (lesson22/out/*.json) and puts their real output into the text (@@OUT name@@, @L4@ for a link to lesson 4).
# HTML: 01_head, 02_split, 03_h22_css, 10_header, 20_read_*.html (Reading), 32_tab_fail.html (Failure lab), 33_tab_atlas.html (Protocol atlas), 39_tab_more.html (Further reading).
# The two labs moved here from the topic root on 2026-12-26; their data: fail/make_data.py (32_js_fail_data.js) and atlas/build_data.py (33_js_0data.js), run by hand after a change.
# JS: every *.js in file-name order, each in its own <script>; 99_js_tabs.js last.
# Links: {{text|url}} (url may be n:<notion id>, or #t-<tab> for a link to a tab); plain <a> tags pass through.
cd "$(dirname "$0")" || exit 1
P=parts; WD=../../src/world
python3 -B lesson22/fill.py || exit 1
{ cat $P/01_head.html $P/02_split.html $P/03_h22_css.html
  python3 -B lesson22/fill.py $P/10_header.html $P/20_read_*.html $P/3*_tab_*.html || touch ../failed
  echo '<div id="jsErr" hidden style="margin:12px 0;padding:10px 12px;border:1px solid #c2703a;border-radius:8px;font:13px/1.5 ui-monospace,Menlo,monospace;white-space:pre-wrap"></div>'
  cat $P/05z_errbox.js.html
  echo '<script>/* world: world_draw.js */'; cat $WD/world_draw.js; echo '</script>'
  for f in $P/*.js; do [ "$(basename "$f")" = 99_js_tabs.js ] && continue; echo "<script>/* $(basename "$f") */"; cat "$f"; echo '</script>'; done
  echo "<script>/* 99_js_tabs.js */"; cat $P/99_js_tabs.js; echo '</script>'
  echo '</div></body></html>'; } | perl -CSD -pe '
s/\{\{([^|{}]+)\|([^{}]+)\}\}/my($t,$u)=($1,$2);if($u=~m{^#(t-[\w-]+)$}){"<a href=\"#\" data-tab=\"$1\">$t<\/a>"}else{$u=~s{^n:}{https:\/\/app.notion.com\/p\/};"<a href=\"$u\" target=\"_blank\" rel=\"noopener noreferrer\">$t<\/a>"}/ge;
' > ../index.html || exit 1
[ -f ../failed ] && { rm ../failed; echo 'fill.py failed'; exit 1; }
if grep -q '{{\|@@OUT\|@@CODE\|@[LN][0-9]' ../index.html; then echo "unexpanded link or output"; grep -o '{{[^}]*}}\|@@[^@]*@@' ../index.html | head; fi
ED=$(printf '\342\200\224')   # the em-dash character, spelled as bytes so this script contains none
if grep -q "$ED" ../index.html; then echo "EM DASH FOUND"; grep -n -o ".\{30\}$ED.\{30\}" ../index.html | head; fi
wc -c ../index.html
