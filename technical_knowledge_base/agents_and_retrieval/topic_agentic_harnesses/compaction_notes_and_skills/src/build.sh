#!/bin/bash
R=$(git -C "$(dirname "$0")" rev-parse --show-toplevel 2>/dev/null) && [ -x "$R/.venv/bin/python3" ] && PATH="$R/.venv/bin:$PATH"; export LC_ALL=en_US.UTF-8
# Assemble ../index.html from parts/ (the template's scheme). memory_layers/make_memory.py (Advanced, B4) and older/extract.py (B1, B2) write their data parts. This page adds: 03_cm_css.html, 04_cm_adv_css.html (the older sections), and build_lesson.py, which fills the @@slots@@ and writes 50_js_cm_data.js from runs/.
# Links: {{text|url}} (url may be n:<notion id>, or #t-<tab> for a link to a tab); plain <a> tags pass through.
cd "$(dirname "$0")" || exit 1
P=parts
python3 -B memory_layers/make_memory.py > /dev/null || exit 1
python3 -B older/extract.py > /dev/null || exit 1
python3 -B build_lesson.py js > $P/50_js_cm_data.js || exit 1
{ cat $P/01_head.html $P/02_split.html $P/03_cm_css.html $P/04_cm_adv_css.html $P/10_header.html $P/20_read_*.html $P/3*_tab_*.html
  echo '<div id="jsErr" hidden style="margin:12px 0;padding:10px 12px;border:1px solid #c2703a;border-radius:8px;font:13px/1.5 ui-monospace,Menlo,monospace;white-space:pre-wrap"></div>'
  cat $P/05z_errbox.js.html; } | python3 -B build_lesson.py > /tmp/cm_$$ || exit 1
{ cat /tmp/cm_$$
  for f in $P/*.js; do [ "$(basename "$f")" = 99_js_tabs.js ] && continue; echo "<script>/* $(basename "$f") */"; cat "$f"; echo '</script>'; done
  echo "<script>/* 99_js_tabs.js */"; cat $P/99_js_tabs.js; echo '</script>'
  echo '</div></body></html>'; } | perl -CSD -pe '
s/\{\{([^|{}]+)\|([^{}]+)\}\}/my($t,$u)=($1,$2);if($u=~m{^#(t-[\w-]+)$}){"<a href=\"#\" data-tab=\"$1\">$t<\/a>"}else{$u=~s{^n:}{https:\/\/app.notion.com\/p\/};"<a href=\"$u\" target=\"_blank\" rel=\"noopener noreferrer\">$t<\/a>"}/ge;
' > ../index.html || exit 1
rm -f /tmp/cm_$$
if grep -q '{{\|@@[A-Z_0-9]*@@\|PENDING-' ../index.html; then echo "unexpanded link or slot"; grep -o '{{[^}]*}}\|@@[A-Z_0-9]*@@\|PENDING-[A-Z0-9]*' ../index.html | head; fi
ED=$(printf '\342\200\224')   # the em-dash character, spelled as bytes so this script contains none
if grep -q "$ED" ../index.html; then echo "EM DASH FOUND"; grep -n -o ".\{30\}$ED.\{30\}" ../index.html | head; fi
wc -c ../index.html
