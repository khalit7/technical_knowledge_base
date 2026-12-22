#!/bin/bash
R=$(git -C "$(dirname "$0")" rev-parse --show-toplevel 2>/dev/null) && [ -x "$R/.venv/bin/python3" ] && PATH="$R/.venv/bin:$PATH"; export LC_ALL=en_US.UTF-8   # pin repo Python (3.12) and locale (glob order): page hashes depend on both
# Assemble ../index.html from parts/ (order and rules: explainer-page/build/scaffold.md; the script comes from lesson 2).
# This page adds to the template: 03_dg_css.html, the course's world scripts, expand.py ($...$ is maths with italic letters),
# [[top//bottom]] for a stacked fraction (hidden slash and brackets, so it reads and copies as text) and insert_code.py (the code and its real output).
# Links: {{text|url}}: external link; url may be n:<notion id> (a page of this knowledge base) or #t-<tab> (switches tab).
cd "$(dirname "$0")" || exit 1
P=parts
reads=$(ls $P/20_read_*.html | LC_ALL=C sort)
tabs=$(ls $P/3*_tab_*.html | LC_ALL=C sort)
js=$(ls $P/*.js | LC_ALL=C sort)
WD=../../src/world   # the course's shared engine (MW) and drawings (MWD)
{ cat $P/01_head.html $P/02_split.html $P/03_dg_css.html
  cat $P/10_header.html $reads $tabs | python3 expand.py
  echo '<div id="jsErr" hidden style="margin:12px 0;padding:10px 12px;border:1px solid #c2703a;border-radius:8px;font:13px/1.5 ui-monospace,Menlo,monospace;white-space:pre-wrap"></div>'
  cat $P/05z_errbox.js.html
  for f in $WD/world.js $WD/world_draw.js; do echo "<script>/* world: $(basename $f) */"; cat "$f"; echo '</script>'; done
  for f in $js; do [ "$(basename "$f")" = 99_js_tabs.js ] && continue; echo "<script>/* $(basename "$f") */"; cat "$f"; echo '</script>'; done
  echo "<script>/* 99_js_tabs.js */"; cat $P/99_js_tabs.js; echo '</script>'
  echo '</body></html>'; } | perl -CSD -pe '
s/\{\{([^|{}]+)\|([^{}]+)\}\}/my($t,$u)=($1,$2);if($u=~m{^#(t-[\w-]+)$}){"<a href=\"#\" data-tab=\"$1\">$t<\/a>"}else{$u=~s{^n:}{https:\/\/app.notion.com\/p\/};"<a href=\"$u\" target=\"_blank\" rel=\"noopener noreferrer\">$t<\/a>"}/ge;
s{\[\[([^\[\]]+?)//([^\[\]]+?)\]\]}{<span class="fr"><span class="nu">$1<span class="vh"> / (</span></span><span class="de">$2<span class="vh">)</span></span></span>}g if !/<pre/;
s{<(sup|sub)>([^<]*[ =\/][^<]*)</\1>}{<$1><span class="vh">(</span>$2<span class="vh">)</span></$1>}g;
' | python3 insert_code.py > ../index.tmp.html || exit 1
mv ../index.tmp.html ../index.html
if grep -q '{{' ../index.html; then echo "unexpanded link"; grep -o '{{[^}]*}}' ../index.html | head; fi
ED=$(printf '\342\200\224')  # the em-dash character, written as bytes so this file contains none
if grep -q "$ED" ../index.html; then echo "EM DASH FOUND"; grep -n -o ".\{30\}$ED.\{30\}" ../index.html | head; fi
wc -c ../index.html
