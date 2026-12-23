#!/bin/bash
R=$(git -C "$(dirname "$0")" rev-parse --show-toplevel 2>/dev/null) && [ -x "$R/.venv/bin/python3" ] && PATH="$R/.venv/bin:$PATH"; export LC_ALL=en_US.UTF-8   # pin repo Python (3.12) and locale (glob order): page hashes depend on both
# Assemble ../index.html from parts/ (the template's scheme). This page adds: mk_lessons.py (what the lessons' pages say today, lessons.json), page_text.py (links to lessons, generated tables), 03_md_css.html, the course's world scripts.
# HTML: 01_head, 02_split, 03_md_css, 10_header, 20_read_*.html (Reading), then the tabs in the order of the tab bar. The atlas tab's data is built by atlas/build_atlas.py; run that first when atlas/ changed.
# JS: every *.js in file-name order, each in its own <script>; 99_js_tabs.js last.
# Links: {{text|url}} (url may be n:<notion id>, or #t-<tab> for a link to a tab); <<lesson#anchor>>: page_text.py. @@T@@: the reading time, from reading_time.txt.
cd "$(dirname "$0")" || exit 1
P=parts; WD=../../src/world
python3 -B mk_lessons.py || touch ../failed
{ cat $P/01_head.html $P/02_split.html $P/03_md_css.html
  python3 -B page_text.py $P/10_header.html $P/20_read_*.html $P/33_tab_atlas.html $P/34_tab_iv.html $P/35_tab_adv_*.html $P/39_tab_more.html || touch ../failed
  echo '<div id="jsErr" hidden style="margin:12px 0;padding:10px 12px;border:1px solid #c2703a;border-radius:8px;font:13px/1.5 ui-monospace,Menlo,monospace;white-space:pre-wrap"></div>'
  cat $P/05z_errbox.js.html
  for f in $WD/small_data.js $WD/world_draw.js; do echo "<script>/* world: $(basename "$f") */"; cat "$f"; echo '</script>'; done
  for f in $P/*.js; do [ "$(basename "$f")" = 99_js_tabs.js ] && continue; echo "<script>/* $(basename "$f") */"; cat "$f"; echo '</script>'; done
  echo "<script>/* 99_js_tabs.js */"; cat $P/99_js_tabs.js; echo '</script>'
  echo '</div></body></html>'; } | T="$(cat reading_time.txt)" perl -CSD -pe '
s/\@\@T\@\@/$ENV{T}/g;
s/\{\{([^|{}]+)\|([^{}]+)\}\}/my($t,$u)=($1,$2);if($u=~m{^#(t-[\w-]+)$}){"<a href=\"#\" data-tab=\"$1\">$t<\/a>"}else{$u=~s{^n:}{https:\/\/app.notion.com\/p\/};"<a href=\"$u\" target=\"_blank\" rel=\"noopener noreferrer\">$t<\/a>"}/ge;
' > ../index.html || exit 1
[ -f ../failed ] && { rm ../failed; echo 'mk_lessons.py or page_text.py failed'; exit 1; }
if grep -q '{{\|@@T@@\|__COURSE__' ../index.html; then echo "unexpanded link"; grep -o '{{[^}]*}}' ../index.html | head; fi
ED=$(printf '\342\200\224')   # the em-dash character, spelled as bytes so this script contains none
if grep -q "$ED" ../index.html; then echo "EM DASH FOUND"; grep -n -o ".\{30\}$ED.\{30\}" ../index.html | head; fi
wc -c ../index.html
