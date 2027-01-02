#!/bin/bash
R=$(git -C "$(dirname "$0")" rev-parse --show-toplevel 2>/dev/null) && [ -x "$R/.venv/bin/python3" ] && PATH="$R/.venv/bin:$PATH"; export LC_ALL=en_US.UTF-8   # pin repo Python (3.12) and locale (glob order): page hashes depend on both
# Assemble ../index.html from parts/ (lesson 15 of the interpretability course, new page 2027-01-02; page prefix it15).
# Data: lesson/make_l15.py reads runs' outputs (data/*.json) and writes data/facts.json (every @@key@@ in the prose; the build
# reports any left unfilled) and parts/22_js_it15_data.js. HTML: 01_head, 02_split, 03_it15_css, 10_header, 20_read_*.html
# (Reading tab, byte order), 3*_tab_*.html (Advanced, Further reading). JS: every *.js in parts/ in file-name order, each in
# its own <script>, 99_js_tabs.js last. Links: {{text|url}}, {{text|n:<notion id>}}, {{text|#t-<tab>}}.
cd "$(dirname "$0")" || exit 1
python3 lesson/make_l15.py >/dev/null || { echo "make_l15 failed"; exit 1; }
P=parts
reads=$(ls $P/20_read_*.html 2>/dev/null | LC_ALL=C sort)
tabs=$(ls $P/3*_tab_*.html 2>/dev/null | LC_ALL=C sort)
js=$(ls $P/*.js 2>/dev/null | LC_ALL=C sort)
{ cat $P/01_head.html $P/02_split.html $P/03_it15_css.html $P/10_header.html
  for f in $reads; do cat "$f"; done
  for f in $tabs; do cat "$f"; done
  echo '<div id="jsErr" hidden style="margin:12px 0;padding:10px 12px;border:1px solid #c2703a;border-radius:8px;font:13px/1.5 ui-monospace,Menlo,monospace;white-space:pre-wrap"></div>'
  cat $P/05z_errbox.js.html
  for f in $js; do [ "$(basename "$f")" = 99_js_tabs.js ] && continue; echo "<script>/* $(basename "$f") */"; cat "$f"; echo '</script>'; done
  echo "<script>/* 99_js_tabs.js */"; cat $P/99_js_tabs.js; echo '</script>'
  echo '</div></body></html>'; } | perl -CSD -MJSON::PP -pe '
BEGIN{local $/;open(my $fh,"<","data/facts.json") or die;$F=JSON::PP->new->utf8(0)->decode(<$fh>);}
s/\@\@([A-Za-z0-9_]+)\@\@/exists $F->{$1}?$F->{$1}:"\@\@$1\@\@"/ge;
s/\{\{([^|{}]+)\|([^{}]+)\}\}/my($t,$u)=($1,$2);if($u=~m{^#(t-[\w-]+)$}){"<a href=\"#\" data-tab=\"$1\">$t<\/a>"}else{$u=~s{^n:}{https:\/\/app.notion.com\/p\/};"<a href=\"$u\" target=\"_blank\" rel=\"noopener noreferrer\">$t<\/a>"}/ge;
' > ../index.html
if grep -q '{{' ../index.html; then echo "unexpanded link"; grep -o '{{[^}]*}}' ../index.html | head; fi
if grep -q '@@[A-Za-z0-9_]*@@' ../index.html; then echo "UNFILLED FACT"; grep -o '@@[A-Za-z0-9_]*@@' ../index.html | sort | uniq -c; fi
ED=$(printf '\342\200\224')  # the em-dash character, written as bytes so this file contains none
if grep -q "$ED" ../index.html; then echo "EM DASH FOUND"; grep -n -o ".\{30\}$ED.\{30\}" ../index.html | head; fi
wc -c ../index.html
