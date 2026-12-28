#!/bin/bash
R=$(git -C "$(dirname "$0")" rev-parse --show-toplevel 2>/dev/null) && [ -x "$R/.venv/bin/python3" ] && PATH="$R/.venv/bin:$PATH"; export LC_ALL=en_US.UTF-8   # pin repo Python (3.12) and locale (glob order): page hashes depend on both
# Assemble ../index.html from parts/ (lesson 3 of the data curation course, rebuilt 2026-12-28; prefix x3 for the lesson, ef for the older page).
# HTML: 01_head, 02_css (older page styles), 02_split (split layout, template), 03_x3_css (the lesson), 04_ef_old_css (older Reading
# styles, scoped to #t-adv), 10_header, 20_read_*.html (Reading tab, the lesson), 3*_tab_*.html (Advanced = the older Reading
# sections, then the older lab tabs), 39_tab_more.html.
# JS: every *.js in parts/ in byte order, each in its own <script>, 99_js_tabs.js last.
# Data: lesson/make_l3.py writes parts/22_js_x3_data.js and data/x3_facts.json (the lesson's numbers, @@key@@ in the parts);
# make_data.py writes parts/22_js_data.js and data/ef_facts.json for the older sections ([[KEY]], filled by fill.py).
# Links: {{text|url}}, {{text|n:<notion id>}}, {{text|#t-<tab>}}.
cd "$(dirname "$0")" || exit 1
python3 -B lesson/make_l3.py > /dev/null || { echo "make_l3 failed"; exit 1; }
python3 -B make_data.py > /dev/null || { echo "make_data failed"; exit 1; }
P=parts
reads=$(ls $P/20_read_*.html | LC_ALL=C sort); tabs=$(ls $P/3*_tab_*.html | LC_ALL=C sort); js=$(ls $P/*.js | LC_ALL=C sort)
{ cat $P/01_head.html $P/02_css.html $P/02_split.html $P/03_x3_css.html $P/04_ef_old_css.html $P/10_header.html
  for f in $reads; do cat "$f"; done
  for f in $tabs; do cat "$f"; done
  echo '<div id="jsErr" hidden style="margin:12px 0;padding:10px 12px;border:1px solid #c2703a;border-radius:8px;font:13px/1.5 ui-monospace,Menlo,monospace;white-space:pre-wrap"></div>'
  cat $P/05z_errbox.js.html
  for f in $js; do b=$(basename "$f"); [ "$b" = 99_js_tabs.js ] && continue; echo "<script>/* $b */"; cat "$f"; echo '</script>'; done
  echo "<script>/* 99_js_tabs.js */"; cat $P/99_js_tabs.js; echo '</script>'
  echo '</div></body></html>'; } | perl -CSD -MJSON::PP -pe '
BEGIN{local $/;open(my $fh,"<","data/x3_facts.json") or die;$F=JSON::PP->new->utf8(0)->decode(<$fh>);}
s/\@\@([a-z0-9_]+)\@\@/exists $F->{$1}?$F->{$1}:"\@\@$1\@\@"/ge;
s/\{\{([^|{}]+)\|([^{}]+)\}\}/my($t,$u)=($1,$2);if($u=~m{^#(t-[\w-]+)$}){"<a href=\"#\" data-tab=\"$1\">$t<\/a>"}else{$u=~s{^n:}{https:\/\/app.notion.com\/p\/};"<a href=\"$u\" target=\"_blank\" rel=\"noopener noreferrer\">$t<\/a>"}/ge;
' | python3 fill.py > ../index.html.part || { echo "fill failed"; rm -f ../index.html.part; exit 1; }
mv ../index.html.part ../index.html
if grep -q '{{' ../index.html; then echo "unexpanded link"; grep -o '{{[^}]*}}' ../index.html | head; fi
if grep -q '@@[a-z0-9_]*@@' ../index.html; then echo "UNFILLED FACT"; grep -o '@@[a-z0-9_]*@@' ../index.html | sort | uniq -c | head -40; fi
ED=$(printf '\342\200\224')  # the em-dash character, written as bytes so this file contains none
if grep -q "$ED" ../index.html; then echo "EM DASH FOUND"; grep -n -o ".\{30\}$ED.\{30\}" ../index.html | head; fi
wc -c ../index.html
