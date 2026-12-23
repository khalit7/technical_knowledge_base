#!/bin/sh
R=$(git -C "$(dirname "$0")" rev-parse --show-toplevel 2>/dev/null) && [ -x "$R/.venv/bin/python3" ] && PATH="$R/.venv/bin:$PATH"; export LC_ALL=en_US.UTF-8   # pin repo Python (3.12) and locale (glob order): page hashes depend on both
# Assemble ../index.html from parts/ (lesson 2 of the databases course: SQL: windows, steps and safe writes).
# HTML: 01_head, 02_split (the split layout CSS, skill template), 03_sw_css (the lesson's classes), 10_header (title and tab bar), 20_read_*.html (the
# lesson, Reading tab), then 3x_tab_*.html in file-name order: 30_tab_adv_a (Advanced: A4, A5, A6 and A12 of the older page "SQL and data modelling"), exercises, Further reading.
# lesson/expand.py fills the lesson's queries, PostgreSQL's recorded answers and small tables from lesson/pg.json (made by lesson/queries.py).
# JS: first the root page's in-page database engine, reused rather than copied (../../src/parts/31_js_sql_a_engine.js: sql.js 1.14.2
# with its WebAssembly inlined; parts/31_js_run.js is this page's copy of the root's loader and runner), then every *.js in parts/ in file-name
# order, each in its own <script> (before them the course's small tables and drawings, ../../src/world/small_data.js and world_draw.js, and the lesson's
# queries, window.SWQ). 23_js_sw_figs.js draws the lesson; 28 to 63 belong to Advanced and the labs. 99_js_tabs.js (the tab wiring) last. 56_js_s3.js is the skill's 3D renderer (template 25_js_s3.js, v2,
# unchanged), after the data and 2D figures; 60 is the one 3D scene, the window frame.
# Links may be written {{text|url}} (url may be n:<notion id>, or #t-<tab> for a link to a tab); plain <a> tags pass through.
cd "$(dirname "$0")"
ROOTP=../../src/parts; WD=../../src/world
for f in $ROOTP/31_js_sql_a_engine.js $WD/small_data.js $WD/world_draw.js lesson/pg.json; do [ -f "$f" ] || { echo "missing $f (the root page's engine and the course's world)"; exit 1; }; done
{ cat parts/01_head.html parts/02_split.html parts/03_sw_css.html parts/10_header.html; python3 lesson/expand.py parts/20_read_*.html
  for f in parts/3*_tab_*.html; do cat "$f"; done
  echo '<div id="jsErr" hidden style="margin:12px 0;padding:10px 12px;border:1px solid #c2703a;border-radius:8px;font:13px/1.5 ui-monospace,Menlo,monospace;white-space:pre-wrap"></div>'
  cat parts/05z_errbox.js.html
  for f in $ROOTP/31_js_sql_a_engine.js; do echo "<script>/* root: $(basename $f) */"; cat "$f"; echo '</script>'; done
  for f in $WD/small_data.js $WD/world_draw.js; do echo "<script>/* course: $(basename $f) */"; cat "$f"; echo '</script>'; done
  echo '<script>'; python3 lesson/expand.py --js parts/20_read_*.html; echo '</script>'
  for f in parts/*.js; do [ "$(basename $f)" = 99_js_tabs.js ] && continue; echo "<script>/* $(basename $f) */"; cat "$f"; echo '</script>'; done
  echo "<script>/* 99_js_tabs.js */"; cat parts/99_js_tabs.js; echo '</script>'
  echo '</div></body></html>'; } | perl -CSD -pe '
s/\{\{([^|{}]+)\|([^{}]+)\}\}/my($t,$u)=($1,$2);if($u=~m{^#(t-[\w-]+)$}){"<a href=\"#\" data-tab=\"$1\">$t<\/a>"}else{$u=~s{^n:}{https:\/\/app.notion.com\/p\/};"<a href=\"$u\" target=\"_blank\" rel=\"noopener noreferrer\">$t<\/a>"}/ge;
' > ../index.html
if grep -q '{{' ../index.html; then echo "unexpanded link"; grep -o '{{[^}]*}}' ../index.html | head; fi
ED=$(printf '\342\200\224')  # the em-dash character, written as bytes so this file contains none
if grep -q "$ED" ../index.html; then echo "EM DASH FOUND"; grep -n -o ".\{30\}$ED.\{30\}" ../index.html | head; fi
wc -c ../index.html
