#!/bin/bash
R=$(git -C "$(dirname "$0")" rev-parse --show-toplevel 2>/dev/null) && [ -x "$R/.venv/bin/python3" ] && PATH="$R/.venv/bin:$PATH"; export LC_ALL=en_US.UTF-8   # pin repo Python (3.12) and locale (glob order): page hashes depend on both
# Assemble ../index.html from parts/ (the template's scheme). Since the page became lesson 4 (26 December 2026) it adds: 03_dn_css.html, the course's world_draw.js, and lesson4/fill.py,
# which writes 40_js_dn_data.js from the runs (lesson4/out/*.json) and puts their real output into the text (@@OUT name@@, @@ROWS name@@, @@V name@@).
# HTML: 01_head, 02_split, 03_dn_css, 10_header, 20_read_*.html (Reading, the lesson), 30_tab_adv_*.html (Advanced, the page as it was before: 0 opens the tab, z closes it), 39_tab_more (Further reading).
# A part may carry its own <style> (deep tabs keep their CSS scoped under their tab id). Data of Advanced: make_data.py writes parts/22_js_data.js from lab/out.
# JS: every *.js in file-name order, each in its own <script>; 99_js_tabs.js last.
# Links: {{text|url}} (url may be n:<notion id>, or #t-<tab> for a link to a tab); plain <a> tags pass through.
cd "$(dirname "$0")" || exit 1
P=parts; WD=../../src/world; rm -f ../failed
python3 -B lesson4/fill.py || exit 1
{ cat $P/01_head.html $P/02_split.html $P/03_dn_css.html
  python3 -B lesson4/fill.py $P/10_header.html $P/20_read_*.html || touch ../failed
  cat $P/3*_tab_*.html
  echo '<div id="jsErr" hidden style="margin:12px 0;padding:10px 12px;border:1px solid #c2703a;border-radius:8px;font:13px/1.5 ui-monospace,Menlo,monospace;white-space:pre-wrap"></div>'
  cat $P/05z_errbox.js.html
  echo '<script>/* world: world_draw.js */'; cat $WD/world_draw.js; echo '</script>'
  for f in $P/*.js; do [ "$(basename "$f")" = 99_js_tabs.js ] && continue; echo "<script>/* $(basename "$f") */"; cat "$f"; echo '</script>'; done
  echo "<script>/* 99_js_tabs.js */"; cat $P/99_js_tabs.js; echo '</script>'
  echo '</div></body></html>'; } | perl -CSD -pe '
s/\{\{([^|{}]+)\|([^{}]+)\}\}/my($t,$u)=($1,$2);if($u=~m{^#(t-[\w-]+)$}){"<a href=\"#\" data-tab=\"$1\">$t<\/a>"}else{$u=~s{^n:}{https:\/\/app.notion.com\/p\/};"<a href=\"$u\" target=\"_blank\" rel=\"noopener noreferrer\">$t<\/a>"}/ge;
' > ../index.html || exit 1
if [ -e ../failed ]; then rm -f ../failed; echo "fill.py failed"; exit 1; fi
if grep -q '{{\|@@OUT\|@@V\|@@ROWS' ../index.html; then echo "unexpanded link or output"; grep -o '{{[^}]*}}\|@@[^@]*@@' ../index.html | head; fi
EM=$(printf '\342\200\224'); if grep -q "$EM" ../index.html; then echo "EM DASH FOUND"; grep -n "$EM" ../index.html | head -3 | cut -c1-200; fi
wc -c ../index.html
