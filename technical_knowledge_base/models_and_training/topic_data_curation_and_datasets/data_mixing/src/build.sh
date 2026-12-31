#!/bin/bash
R=$(git -C "$(dirname "$0")" rev-parse --show-toplevel 2>/dev/null) && [ -x "$R/.venv/bin/python3" ] && PATH="$R/.venv/bin:$PATH"; export LC_ALL=en_US.UTF-8   # pin repo Python (3.12) and locale (glob order): page hashes depend on both
# Assemble ../index.html from parts/ (lesson 11 of the data curation course, rebuilt 2026-12-28 on lesson 2's scheme).
# HTML: 01_head, 02_split, 03_ms_css (the lesson's CSS), 04_mx2_css (the old page's CSS), 10_header, 20_read_*.html (Reading tab),
# then 3*_tab_*.html (Advanced: 30 new, 31 the old page's sections for this lesson, 32 and 33 those lessons 12 and 13 take over with
# the copies from two other pages; 34 Token-budget planner; 36 CPT recipes; 38 the Mixing lab copied from the course root; 39
# Further reading).
# JS: the old page's data (22_, from data/mx2_data.json), this lesson's data (window.MS from data/l11_data.json), then every *.js in
# parts/ in file-name order, 99_js_tabs.js last. The old page's scripts for sections now in Advanced (24_, 25_, 27_, 28_, copied back from old/parts with RD.onRender made RD.onRenderAdv) register on the
# Advanced tab through RD.onRenderAdv (21_js_rd_page.js).
# 04_, 24_, 25_, 27_, 28_, 31_ to 33_, 38_ and 54_ are written by lesson/make_adv.py from src/old/parts, the root's parts and two other
# pages (run by hand after a change there). data/l11_data.json and data/l11_facts.json are written by runs/make_data.py (world
# venv; not run here). Prose numbers written @@key@@ are filled from data/l11_facts.json; a missing key is reported.
# Links: {{text|url}} becomes a link (url may be n:<notion id>, or #t-<tab> for a link to a tab).
cd "$(dirname "$0")" || exit 1
python3 recompute.py > /dev/null || { echo "recompute failed"; exit 1; }
python3 cpt/recompute_cpt.py > /dev/null || { echo "cpt recompute failed"; exit 1; }   # writes parts/26_js_cpt_data.js (window.CPT)
{ printf 'window.MX2='; cat data/mx2_data.json; printf ';\n'; } > parts/22_js_data.js
P=parts
reads=$(ls $P/20_read_*.html | LC_ALL=C sort)
tabs=$(ls $P/3*_tab_*.html | LC_ALL=C sort)
js=$(ls $P/*.js | LC_ALL=C sort)
{ cat $P/01_head.html $P/02_split.html $P/03_ms_css.html $P/04_mx2_css.html $P/10_header.html
  for f in $reads; do cat "$f"; done
  for f in $tabs; do cat "$f"; done
  echo '<div id="jsErr" hidden style="margin:12px 0;padding:10px 12px;border:1px solid #c2703a;border-radius:8px;font:13px/1.5 ui-monospace,Menlo,monospace;white-space:pre-wrap"></div>'
  cat $P/05z_errbox.js.html
  printf '<script>/* data/l11_data.json (runs/make_data.py) */\nwindow.MS='; cat data/l11_data.json; printf ';\n</script>\n'
  for f in $js; do b=$(basename "$f"); [ "$b" = 99_js_tabs.js ] && continue; echo "<script>/* $b */"; cat "$f"; echo '</script>'; done
  echo "<script>/* 99_js_tabs.js */"; cat $P/99_js_tabs.js; echo '</script>'
  echo '</div></body></html>'; } | perl -CSD -MJSON::PP -pe '
BEGIN{local $/;open(my $fh,"<:raw","data/l11_facts.json") or die "facts";$F=JSON::PP->new->utf8(1)->decode(<$fh>);}
s/\@\@([a-z0-9_]+)\@\@/exists $F->{$1}?$F->{$1}:"\@\@$1\@\@"/ge;
s/\{\{([^|{}]+)\|([^{}]+)\}\}/my($t,$u)=($1,$2);if($u=~m{^#(t-[\w-]+)$}){"<a href=\"#\" data-tab=\"$1\">$t<\/a>"}else{$u=~s{^n:}{https:\/\/app.notion.com\/p\/};"<a href=\"$u\" target=\"_blank\" rel=\"noopener noreferrer\">$t<\/a>"}/ge;
' > ../index.html
if grep -q '{{' ../index.html; then echo "unexpanded link"; grep -o '{{[^}]*}}' ../index.html | head; fi
if grep -q '@@[A-Za-z0-9_]*@@' ../index.html; then echo "UNFILLED FACT"; grep -o '@@[A-Za-z0-9_]*@@' ../index.html | sort | uniq -c; fi
ED=$(printf '\342\200\224')  # the em-dash character, written as bytes so this file contains none
if grep -q "$ED" ../index.html; then echo "EM DASH FOUND"; grep -n -o ".\{30\}$ED.\{30\}" ../index.html | head; fi
wc -c ../index.html
