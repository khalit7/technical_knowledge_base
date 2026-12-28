#!/bin/bash
R=$(git -C "$(dirname "$0")" rev-parse --show-toplevel 2>/dev/null) && [ -x "$R/.venv/bin/python3" ] && PATH="$R/.venv/bin:$PATH"; export LC_ALL=en_US.UTF-8   # pin repo Python (3.12) and locale (glob order): page hashes depend on both
# Assemble ../index.html from parts/.
# lesson13/fill.py writes 50_js_fu_data.js from the runs (lesson13/out/) and puts their real output into the text (@@OUT name@@, @@V name@@, @@FILE name@@, @@KERNEL file:name@@); ../../src/world/world_draw.js is the course's shared drawings.
# HTML: 01_head, 02_split (the split layout, a skill template), 10_header (title and tab bar), 03_fu_css, 20_read_*.html (Reading: lesson 13), then 3x_tab_*.html (30 Advanced, 33 Kernel lab, 39 Further reading).
# JS: every *.js in parts/ in file-name order, each in its own <script>, 99_js_tabs.js (the tab wiring) last.
# Links may be written {{text|url}} (url may be n:<notion id>, or #t-<tab> for a link to a tab); plain <a> tags pass through.
cd "$(dirname "$0")" || exit 1
python3 -B lesson13/fill.py || exit 1
{ cat parts/01_head.html parts/02_split.html parts/03_fu_css.html
  python3 -B lesson13/fill.py parts/10_header.html parts/20_read_*.html parts/3*_tab_*.html || touch ../failed
  echo '<div id="jsErr" hidden style="margin:12px 0;padding:10px 12px;border:1px solid #c2703a;border-radius:8px;font:13px/1.5 ui-monospace,Menlo,monospace;white-space:pre-wrap"></div>'
  cat parts/05z_errbox.js.html
  echo '<script>/* world: world_draw.js */'; cat ../../src/world/world_draw.js; echo '</script>'
  echo '<script>/* the data of the Kernel lab: src/lab/out/data.json of the root of the topic, the only copy */'; printf 'window.LABD='; sed 's#</#<\\/#g' ../../src/lab/out/data.json; echo ';</script>'
  for f in parts/*.js; do [ "$(basename $f)" = 99_js_tabs.js ] && continue; echo "<script>/* $(basename $f) */"; cat "$f"; echo '</script>'; done
  echo "<script>/* 99_js_tabs.js */"; cat parts/99_js_tabs.js; echo '</script>'
  echo '</div></body></html>'; } | perl -CSD -pe '
s/\{\{([^|{}]+)\|([^{}]+)\}\}/my($t,$u)=($1,$2);if($u=~m{^#(t-[\w-]+)$}){"<a href=\"#\" data-tab=\"$1\">$t<\/a>"}else{$u=~s{^n:}{https:\/\/app.notion.com\/p\/};"<a href=\"$u\" target=\"_blank\" rel=\"noopener noreferrer\">$t<\/a>"}/ge;
' > ../index.html
[ -f ../failed ] && { rm ../failed; echo 'fill.py failed'; exit 1; }
if grep -q '{{\|@@[A-Z]' ../index.html; then echo "unexpanded link or output"; grep -o '{{[^}]*}}\|@@[^@]*@@' ../index.html | head; fi
ED=$(printf '\342\200\224'); if grep -q "$ED" ../index.html; then echo "EM DASH FOUND"; grep -n -o ".\{30\}$ED.\{30\}" ../index.html | head; fi
wc -c ../index.html
