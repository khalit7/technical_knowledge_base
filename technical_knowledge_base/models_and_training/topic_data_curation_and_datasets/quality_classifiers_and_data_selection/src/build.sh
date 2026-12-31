#!/bin/bash
R=$(git -C "$(dirname "$0")" rev-parse --show-toplevel 2>/dev/null) && [ -x "$R/.venv/bin/python3" ] && PATH="$R/.venv/bin:$PATH"; export LC_ALL=en_US.UTF-8   # pin repo Python (3.12) and locale (glob order): page hashes depend on both
# Assemble ../index.html from parts/ (lesson 7 of the data curation course, rebuilt 2026-12-28 on lesson 2's scheme).
# HTML: 01_head, 02_split, 03_ql_css (the lesson's CSS), 04_qc_css (the old page's CSS, scoped to #t-adv), 10_header, 20_read_*.html
# (Reading tab), then 3*_tab_*.html (Advanced: 35 new, 36 the old page's sections, 37 those lesson 8 takes over; 38 the Quality lab
# copied from the course root; 39 Further reading).
# JS: the lesson's data (22_, written by lesson/make_data.py, world venv; not run here) and figures (23_); 30_ hooks the old page's
# scripts (41_ to 49_, with data/qc_data.json injected as window.QC) to the Advanced tab; 53_ the Quality lab; 99_js_tabs.js last.
# 36_ to 38_, 4x_ and 53_ are written by lesson/make_adv.py from src/old/parts and the root's parts (run by hand after a change there).
# Prose numbers written @@key@@ are filled from data/facts.json (the old page's measured values) and lesson/facts_l7.json (this
# lesson's runs, from make_data.py); a missing key is reported.
# Links: {{text|url}} becomes a link (url may be n:<notion id>, or #t-<tab> for a link to a tab).
cd "$(dirname "$0")" || exit 1
P=parts
reads=$(ls $P/20_read_*.html | LC_ALL=C sort)
tabs=$(ls $P/3*_tab_*.html | LC_ALL=C sort)
js=$(ls $P/*.js | LC_ALL=C sort)
{ cat $P/01_head.html $P/02_split.html $P/03_ql_css.html $P/04_qc_css.html $P/10_header.html
  for f in $reads; do cat "$f"; done
  for f in $tabs; do cat "$f"; done
  echo '<div id="jsErr" hidden style="margin:12px 0;padding:10px 12px;border:1px solid #c2703a;border-radius:8px;font:13px/1.5 ui-monospace,Menlo,monospace;white-space:pre-wrap"></div>'
  cat $P/05z_errbox.js.html
  printf '<script>/* data/qc_data.json (the old page) */\nwindow.QC='; cat data/qc_data.json; printf ';\n</script>\n'
  for f in $js; do b=$(basename "$f"); [ "$b" = 99_js_tabs.js ] && continue; echo "<script>/* $b */"; cat "$f"; echo '</script>'; done
  echo "<script>/* 99_js_tabs.js */"; cat $P/99_js_tabs.js; echo '</script>'
  echo '</div></body></html>'; } | perl -CSD -MJSON::PP -pe '
BEGIN{local $/;my %F;for my $fn ("data/facts.json","lesson/facts_l7.json"){open(my $fh,"<:raw",$fn) or die "$fn";my $j=JSON::PP->new->utf8(1)->decode(<$fh>);%F=(%F,%$j)}$F=\%F;}
s/\@\@([a-z0-9_]+)\@\@/exists $F->{$1}?$F->{$1}:"\@\@$1\@\@"/ge;
s/\{\{([^|{}]+)\|([^{}]+)\}\}/my($t,$u)=($1,$2);if($u=~m{^#(t-[\w-]+)$}){"<a href=\"#\" data-tab=\"$1\">$t<\/a>"}else{$u=~s{^n:}{https:\/\/app.notion.com\/p\/};"<a href=\"$u\" target=\"_blank\" rel=\"noopener noreferrer\">$t<\/a>"}/ge;
' > ../index.html
if grep -q '{{' ../index.html; then echo "unexpanded link"; grep -o '{{[^}]*}}' ../index.html | head; fi
if grep -q '@@[a-z0-9_]*@@' ../index.html; then echo "UNFILLED FACT"; grep -o '@@[a-z0-9_]*@@' ../index.html | sort | uniq -c; fi
ED=$(printf '\342\200\224')  # the em-dash character, written as bytes so this file contains none
if grep -q "$ED" ../index.html; then echo "EM DASH FOUND"; grep -n -o ".\{30\}$ED.\{30\}" ../index.html | head; fi
wc -c ../index.html
