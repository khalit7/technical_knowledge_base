#!/bin/bash
R=$(git -C "$(dirname "$0")" rev-parse --show-toplevel 2>/dev/null) && [ -x "$R/.venv/bin/python3" ] && PATH="$R/.venv/bin:$PATH"; export LC_ALL=en_US.UTF-8   # pin repo Python (3.12) and locale (glob order): page hashes depend on both
# Assemble ../index.html from parts/ (the template's scheme), as lesson 0 of the data curation course (rebuilt 2027-01-01).
# HTML: 01_head, 02_split (the split layout template), 03_l0_css (lesson CSS, from lesson 2's), 10_header, the Reading parts 20_read_*.html
# in byte order, then 3x_tab_*.html (Advanced 30_, Pipeline lab 31_, Post-training data lab 35_, Further reading 39_).
# First, src/lesson0/make_l0.py writes parts/22_js_l0_data.js and parts/20_read_v_course.html (the course list, with each lesson's
# time read from its own header). JS: every *.js in parts/ in byte order, each in its own <script>; the course world's shared drawing
# scripts (world/world_data.js and world_draw.js, read only) are included before the first part not numbered 2x; 99_js_tabs.js last.
# Links may be written {{text|url}} (url may be n:<notion id>, or #t-<tab> for a link to a tab); plain <a> tags pass through.
cd "$(dirname "$0")" || exit 1
P=parts
WD=world
python3 -B lesson0/make_l0.py || exit 1
reads=$(ls $P/20_read_*.html | LC_ALL=C sort)
tabs=$(ls $P/3*_tab_*.html | LC_ALL=C sort)
js=$(ls $P/*.js | LC_ALL=C sort)
{ cat $P/01_head.html $P/02_split.html $P/03_l0_css.html $P/10_header.html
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
' > ../index.html
if grep -q '{{' ../index.html; then echo "unexpanded link"; grep -o '{{[^}]*}}' ../index.html | head; fi
ED=$(printf '\342\200\224')  # the em-dash character, written as bytes so this file contains none
if grep -q "$ED" ../index.html; then echo "EM DASH FOUND"; grep -n -o ".\{30\}$ED.\{30\}" ../index.html | head; fi
wc -c ../index.html
