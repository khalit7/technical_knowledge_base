#!/bin/bash
R=$(git -C "$(dirname "$0")" rev-parse --show-toplevel 2>/dev/null) && [ -x "$R/.venv/bin/python3" ] && PATH="$R/.venv/bin:$PATH"; export LC_ALL=en_US.UTF-8   # pin repo Python (3.12) and locale (glob order): page hashes depend on both
# Assemble ../index.html from parts/ (order and rules: explainer-page/build/scaffold.md). Run with bash.
# This lesson adds to the template: 03_pz_css.html, the course's world scripts, page_text.py (maths and printed code in the new parts).
# 30_tab_adv_b.html to _f keep the anchors of this page's first version; their LaTeX becomes MathML at the end (html_utils/tex2mathml.mjs).
# 23_js_data.js (the weights of D4) is written here from inputs/numbers.json (recompute.py).
# Links: {{text|url}}: external link; url may be n:<notion id> (a page of this knowledge base) or #t-<tab> (switches tab).
cd "$(dirname "$0")" || exit 1
P=parts
python3 -c "import json;print('window.VIN='+json.dumps({'w12':json.load(open('inputs/numbers.json'))['w12']})+';')" > $P/23_js_data.js || exit 1
reads=$(ls $P/20_read_*.html | LC_ALL=C sort)
js=$(ls $P/*.js | LC_ALL=C sort)
WD=../../src/world   # the course's shared engine (MW) and drawings (MWD)
{ cat $P/01_head.html $P/02_split.html $P/03_pz_css.html $P/04_adv_css.html
  python3 -B page_text.py $P/10_header.html $reads $P/30_tab_adv_a.html || exit 1
  cat $(ls $P/30_tab_adv_[b-z].html | LC_ALL=C sort); echo '</div>'
  cat $P/39_tab_more.html
  echo '<div id="jsErr" hidden style="margin:12px 0;padding:10px 12px;border:1px solid #c2703a;border-radius:8px;font:13px/1.5 ui-monospace,Menlo,monospace;white-space:pre-wrap"></div>'
  cat $P/05z_errbox.js.html
  for f in $WD/world.js $WD/world_draw.js; do echo "<script>/* world: $(basename $f) */"; cat "$f"; echo '</script>'; done
  for f in $js; do [ "$(basename "$f")" = 99_js_tabs.js ] && continue; echo "<script>/* $(basename "$f") */"; cat "$f"; echo '</script>'; done
  echo "<script>/* 99_js_tabs.js */"; cat $P/99_js_tabs.js; echo '</script>'
  echo '</body></html>'; } | perl -CSD -pe '
s/\{\{([^|{}]+)\|([^{}]+)\}\}/my($t,$u)=($1,$2);if($u=~m{^#(t-[\w-]+)$}){"<a href=\"#\" data-tab=\"$1\">$t<\/a>"}else{$u=~s{^n:}{https:\/\/app.notion.com\/p\/};"<a href=\"$u\" target=\"_blank\" rel=\"noopener noreferrer\">$t<\/a>"}/ge;
' > ../index.raw.html || exit 1
node ../../../../../html_utils/tex2mathml.mjs < ../index.raw.html > ../index.tmp.html || exit 1
rm -f ../index.raw.html; mv ../index.tmp.html ../index.html
if grep -q '{{' ../index.html; then echo "unexpanded link"; grep -o '{{[^}]*}}' ../index.html | head; fi
ED=$(printf '\342\200\224')  # the em-dash character, written as bytes so this file contains none
if grep -q "$ED" ../index.html; then echo "EM DASH FOUND"; grep -n -o ".\{30\}$ED.\{30\}" ../index.html | head; fi
wc -c ../index.html
