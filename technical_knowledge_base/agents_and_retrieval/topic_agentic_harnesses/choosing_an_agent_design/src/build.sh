#!/bin/bash
R=$(git -C "$(dirname "$0")" rev-parse --show-toplevel 2>/dev/null) && [ -x "$R/.venv/bin/python3" ] && PATH="$R/.venv/bin:$PATH"; export LC_ALL=en_US.UTF-8   # pin repo Python (3.12) and locale (glob order): page hashes depend on both
# Assemble ../index.html from parts/. HTML: 01_head, 02_split, 03_da_css, 04_old_css, 10_header, 20_read_* (Reading), 3*_tab_* (30 and 31 Advanced, 33 recorded runs, 39 Further reading). JS: parts/*.js in name order, 99 last.
# build_lesson.py fills @@SLOTS@@ (facts.py: table and chart of section 2; waits.json: sentences that wait for a lesson; reading_time.json), [[L5#ec-look|text]] links to lessons (lessons.json: id, name, live or not),
# {{text|url}} links: url may be n:<notion id>, #t-<tab>, or cx gm oc ai oh ms:<path>#L1-L2 for the source of the six harnesses of October at the pinned commit.
cd "$(dirname "$0")" || exit 1
P=parts
python3 -B build_lesson.py js > $P/50_js_da_data.js || exit 1
{ cat $P/01_head.html $P/02_split.html $P/03_da_css.html $P/04_old_css.html $P/10_header.html $P/20_read_*.html $P/3*_tab_*.html
  echo '<div id="jsErr" hidden style="margin:12px 0;padding:10px 12px;border:1px solid #c2703a;border-radius:8px;font:13px/1.5 ui-monospace,Menlo,monospace;white-space:pre-wrap"></div>'
  cat $P/05z_errbox.js.html; } | python3 -B build_lesson.py > ../index.html.tmp || exit 1
{ cat ../index.html.tmp
  for f in $P/*.js; do [ "$(basename "$f")" = 99_js_tabs.js ] && continue; echo "<script>/* $(basename "$f") */"; cat "$f"; echo '</script>'; done
  echo "<script>/* 99_js_tabs.js */"; cat $P/99_js_tabs.js; echo '</script>'
  echo '</body></html>'; } > ../index.html
rm -f ../index.html.tmp
ED=$(printf '\342\200\224')   # the em-dash character, spelled as bytes so this script contains none
if grep -q "$ED" ../index.html; then echo "EM DASH FOUND"; grep -n -o ".\{30\}$ED.\{30\}" ../index.html | head; fi
wc -c ../index.html
