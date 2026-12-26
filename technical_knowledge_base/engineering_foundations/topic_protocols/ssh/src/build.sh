#!/bin/bash
R=$(git -C "$(dirname "$0")" rev-parse --show-toplevel 2>/dev/null) && [ -x "$R/.venv/bin/python3" ] && PATH="$R/.venv/bin:$PATH"; export LC_ALL=en_US.UTF-8   # pin repo Python (3.12) and locale (glob order): page hashes depend on both
# Assemble ../index.html from parts/ (the template's scheme). This page adds: 03_l20_css.html, the course's world_draw.js, and lesson20/fill.py, which
# writes 45_js_l20_data.js from the runs (lesson20/out/*.json) and puts their real output into the text (@@OUT name@@, @@V name@@).
# HTML: 01_head, 02_split, 03_l20_css, 10_header, 20_read_*.html (Reading), 3*_tab_*.html (Advanced: the older page; Error decoder; Further reading), file-name order.
# JS: every *.js in file-name order, each in its own <script>; 99_js_tabs.js last. 21_js_data.js, 23 to 30 and 40 to 44 belong to the Advanced tab, 32 to the Error decoder.
# Numbers written [[key]] in the older parts are filled from numbers.json by fill_numbers.py (make_data.py writes it from raw/).
# Links: {{text|url}} (url may be n:<notion id>, or #t-<tab> for a link to a tab); plain <a> tags pass through.
cd "$(dirname "$0")" || exit 1
P=parts; WD=../../src/world
python3 -B lesson20/fill.py || exit 1
{ cat $P/01_head.html $P/02_split.html $P/03_l20_css.html
  python3 -B lesson20/fill.py $P/10_header.html $P/20_read_*.html $P/3*_tab_*.html || touch ../failed
  echo '<div id="jsErr" hidden style="margin:12px 0;padding:10px 12px;border:1px solid #c2703a;border-radius:8px;font:13px/1.5 ui-monospace,Menlo,monospace;white-space:pre-wrap"></div>'
  cat $P/05z_errbox.js.html
  echo '<script>/* world: world_draw.js */'; cat $WD/world_draw.js; echo '</script>'
  for f in $P/*.js; do [ "$(basename "$f")" = 99_js_tabs.js ] && continue; echo "<script>/* $(basename "$f") */"; cat "$f"; echo '</script>'; done
  echo "<script>/* 99_js_tabs.js */"; cat $P/99_js_tabs.js; echo '</script>'
  echo '</div></body></html>'; } | perl -CSD -pe '
s/\{\{([^|{}]+)\|([^{}]+)\}\}/my($t,$u)=($1,$2);if($u=~m{^#(t-[\w-]+)$}){"<a href=\"#\" data-tab=\"$1\">$t<\/a>"}else{$u=~s{^n:}{https:\/\/app.notion.com\/p\/};"<a href=\"$u\" target=\"_blank\" rel=\"noopener noreferrer\">$t<\/a>"}/ge;
' | python3 -B fill_numbers.py > ../index.html || exit 1
[ -f ../failed ] && { rm ../failed; echo 'fill.py failed'; exit 1; }
if grep -q '{{\|@@OUT\|@@V' ../index.html; then echo "unexpanded link or output"; grep -o '{{[^}]*}}\|@@[^@]*@@' ../index.html | head; fi
ED=$(printf '\342\200\224')   # the em-dash character, spelled as bytes so this script contains none
if grep -q "$ED" ../index.html; then echo "EM DASH FOUND"; grep -n -o ".\{30\}$ED.\{30\}" ../index.html | head; fi
wc -c ../index.html
