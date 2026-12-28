#!/bin/bash
R=$(git -C "$(dirname "$0")" rev-parse --show-toplevel 2>/dev/null) && [ -x "$R/.venv/bin/python3" ] && PATH="$R/.venv/bin:$PATH"; export LC_ALL=en_US.UTF-8   # pin repo Python (3.12) and locale (glob order): page hashes depend on both
# Assemble ../index.html from parts/ (the template's scheme, lesson 4 of the data curation course, prefix lr).
# This page adds: 03_lr_css.html (its CSS), 04_old_ef_css.html (the older extraction page's CSS, for the units copied
# from it), the course world's shared drawing scripts (../../src/world/world_data.js and world_draw.js, read only,
# included after the page's data parts 2x_), and data/make_page_data.py, which writes parts/22_js_lr_data.js and
# data/facts.json from data/*.json. Prose numbers written [[key]] are filled from data/facts.json by data/fill.py
# (an unknown key stops the build). Parts 35_tab_adv_c_old.html, 36_, 37_, 38_tab_*.html and 4x_js_old_*.js are the
# older pages' units, copied unchanged by old/port_old.py.
# Links: {{text|url}} becomes an external link (new tab); url may be n:<notion id> (a Notion page) or #t-<tab> (switches tab).
cd "$(dirname "$0")" || exit 1
P=parts
WD=../../src/world
python3 -B data/make_page_data.py || exit 1
reads=$(ls $P/20_read_*.html 2>/dev/null | LC_ALL=C sort)
tabs=$(ls $P/3*_tab_*.html 2>/dev/null | LC_ALL=C sort)
js=$(ls $P/*.js 2>/dev/null | LC_ALL=C sort)
{ cat $P/01_head.html $P/02_split.html $P/03_lr_css.html $P/04_old_ef_css.html $P/10_header.html
  for f in $reads; do cat "$f"; done
  for f in $tabs; do cat "$f"; done
  echo '<div id="jsErr" hidden style="margin:12px 0;padding:10px 12px;border:1px solid #c2703a;border-radius:8px;font:13px/1.5 ui-monospace,Menlo,monospace;white-space:pre-wrap"></div>'
  cat $P/05z_errbox.js.html
  world_done=
  for f in $js; do b=$(basename "$f"); [ "$b" = 99_js_tabs.js ] && continue
    case "$b" in 2*) ;; *) if [ -z "$world_done" ]; then world_done=1; for g in world_data.js world_draw.js; do echo "<script>/* world/$g */"; cat $WD/$g; echo '</script>'; done; fi;; esac
    echo "<script>/* $b */"; cat "$f"; echo '</script>'; done
  echo "<script>/* 99_js_tabs.js */"; cat $P/99_js_tabs.js; echo '</script>'
  echo '</body></html>'; } | perl -CSD -pe '
s/\{\{([^|{}]+)\|([^{}]+)\}\}/my($t,$u)=($1,$2);if($u=~m{^#(t-[\w-]+)$}){"<a href=\"#\" data-tab=\"$1\">$t<\/a>"}else{$u=~s{^n:}{https:\/\/app.notion.com\/p\/};"<a href=\"$u\" target=\"_blank\" rel=\"noopener noreferrer\">$t<\/a>"}/ge;
' | python3 -B data/fill.py > ../index.html.part || { echo "fill failed"; rm -f ../index.html.part; exit 1; }
mv ../index.html.part ../index.html
if grep -q '{{' ../index.html; then echo "unexpanded link"; grep -o '{{[^}]*}}' ../index.html | head; fi
ED=$(printf '\342\200\224')  # the em-dash character, written as bytes so this file contains none
if grep -q "$ED" ../index.html; then echo "EM DASH FOUND"; grep -n -o ".\{30\}$ED.\{30\}" ../index.html | head; fi
wc -c ../index.html
