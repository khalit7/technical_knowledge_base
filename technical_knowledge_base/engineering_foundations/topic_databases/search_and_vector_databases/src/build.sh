#!/bin/bash
R=$(git -C "$(dirname "$0")" rev-parse --show-toplevel 2>/dev/null) && [ -x "$R/.venv/bin/python3" ] && PATH="$R/.venv/bin:$PATH"; export LC_ALL=en_US.UTF-8   # pin repo Python (3.12) and locale (glob order): page hashes depend on both
# Assemble ../index.html from parts/ (the scheme of lesson 5). Two sources of numbers: lesson17/build_data.py puts recorded output into the Reading tab (@@OUT part|key@@, @@PLAN ...@@, @@FILE name@@)
# and writes 50_js_sw_data.js; build_data.py (the page before it became lesson 17) writes 22_js_data.js and facts.json, which fills @@key@@ in the Advanced tab.
# HTML: 01_head, 02_split, 03_sw_css, 10_header, 20_read_*.html (Reading), 3*_tab_*.html (Advanced, Retrievers side by side, Further reading; file-name order).
# JS: every *.js in file-name order, each in its own <script>; 21z_js_adv_on to 49_js_adv_off belong to the Advanced tab and the lab; 99_js_tabs.js last.
# Links: {{text|url}} (url may be n:<notion id>, or #t-<tab> for a link to a tab); plain <a> tags pass through.
cd "$(dirname "$0")" || exit 1
P=parts; WD=../../src/world; rm -f ../failed
python3 -B build_data.py && python3 -B lesson17/build_data.py || exit 1
{ cat $P/01_head.html $P/02_split.html $P/03_sw_css.html
  python3 -B lesson17/build_data.py $P/10_header.html $P/20_read_*.html $P/3*_tab_*.html || touch ../failed
  echo '<div id="jsErr" hidden style="margin:12px 0;padding:10px 12px;border:1px solid #c2703a;border-radius:8px;font:13px/1.5 ui-monospace,Menlo,monospace;white-space:pre-wrap"></div>'
  cat $P/05z_errbox.js.html
  for f in $WD/small_data.js $WD/world_draw.js; do echo "<script>/* world: $(basename "$f") */"; cat "$f"; echo '</script>'; done
  for f in $P/*.js; do [ "$(basename "$f")" = 99_js_tabs.js ] && continue; echo "<script>/* $(basename "$f") */"; cat "$f"; echo '</script>'; done
  echo "<script>/* 99_js_tabs.js */"; cat $P/99_js_tabs.js; echo '</script>'
  echo '</div></body></html>'; } | perl -CSD -pe '
s/\{\{([^|{}]+)\|([^{}]+)\}\}/my($t,$u)=($1,$2);if($u=~m{^#(t-[\w-]+)$}){"<a href=\"#\" data-tab=\"$1\">$t<\/a>"}else{$u=~s{^n:}{https:\/\/app.notion.com\/p\/};"<a href=\"$u\" target=\"_blank\" rel=\"noopener noreferrer\">$t<\/a>"}/ge;
' > ../index.html || exit 1
[ -f ../failed ] && { rm ../failed; echo 'build_data.py failed'; exit 1; }
python3 - <<'PY' || exit 1
import re, json, html
s = open('../index.html').read(); f = json.load(open('facts.json'))
missing = sorted(set(k for k in re.findall(r'@@([a-z0-9_]+)@@', s) if k not in f))
if missing: print('MISSING FACTS', missing)
s = re.sub(r'@@([a-z0-9_]+)@@', lambda m: html.escape(str(f.get(m.group(1), '@@' + m.group(1) + '@@')), quote=False), s)
open('../index.html', 'w').write(s)
PY
if grep -q '{{\|@@OUT\|@@PLAN\|@@FILE\|@@T@@' ../index.html; then echo "unexpanded link or output"; grep -o '{{[^}]*}}\|@@[^@]*@@' ../index.html | head; fi
ED=$(printf '\342\200\224')   # the em-dash character, spelled as bytes so this script contains none
if grep -q "$ED" ../index.html; then echo "EM DASH FOUND"; grep -n -o ".\{30\}$ED.\{30\}" ../index.html | head; fi
wc -c ../index.html
