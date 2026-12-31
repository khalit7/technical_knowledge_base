#!/bin/bash
R=$(git -C "$(dirname "$0")" rev-parse --show-toplevel 2>/dev/null) && [ -x "$R/.venv/bin/python3" ] && PATH="$R/.venv/bin:$PATH"; export LC_ALL=en_US.UTF-8   # pin repo Python (3.12) and locale (glob order): page hashes depend on both
# Assemble ../index.html from parts/ (the template's scheme, as lesson 2). This page adds: 03_pm_css.html (its CSS), 04_mx2_css.html
# (the October page's CSS, for its sections in Advanced), and data/l12_data.json (window.PM) with data/l12_facts.json, both
# written by runs/make_data.py (world venv; reads the runs under ~/kb_data/data/l12; not run here). Prose numbers written
# @@key@@ are filled from data/l12_facts.json; a missing key is reported.
# Parts copied from other pages (read only, by lesson/make_old.py): 04_mx2_css.html, 21_js_rd_page.js, 22_js_mx2_data.js,
# 23_js_old_pred.js, 24_js_mx2_rd2.js, 25_js_*.js, 29_js_sc_rm.js, 37_tab_adv_old.html, 38_tab_mix_*.html, 54_js_mx_*.js.
# Links: {{text|url}} becomes a link (url may be n:<notion id>, or #t-<tab> for a link to a tab).
cd "$(dirname "$0")" || exit 1
P=parts
reads=$(ls $P/20_read_*.html | LC_ALL=C sort)
tabs=$(ls $P/3*_tab_*.html | LC_ALL=C sort)
js=$(ls $P/*.js | LC_ALL=C sort)
{ cat $P/01_head.html $P/02_split.html $P/03_pm_css.html $P/04_mx2_css.html $P/10_header.html
  for f in $reads; do cat "$f"; done
  for f in $tabs; do cat "$f"; done
  echo '<div id="jsErr" hidden style="margin:12px 0;padding:10px 12px;border:1px solid #c2703a;border-radius:8px;font:13px/1.5 ui-monospace,Menlo,monospace;white-space:pre-wrap"></div>'
  cat $P/05z_errbox.js.html
  printf '<script>/* data/l12_data.json (runs/make_data.py) */\nwindow.PM='; cat data/l12_data.json; printf ';\n</script>\n'
  for f in $js; do b=$(basename "$f"); [ "$b" = 99_js_tabs.js ] && continue; echo "<script>/* $b */"; cat "$f"; echo '</script>'; done
  echo "<script>/* 99_js_tabs.js */"; cat $P/99_js_tabs.js; echo '</script>'
  echo '</div></body></html>'; } | perl -CSD -MJSON::PP -pe '
BEGIN{local $/;open(my $fh,"<:raw","data/l12_facts.json") or die "facts";$F=JSON::PP->new->utf8(1)->decode(<$fh>);}
s/\@\@([a-z0-9_]+)\@\@/exists $F->{$1}?$F->{$1}:"\@\@$1\@\@"/ge;
s/\{\{([^|{}]+)\|([^{}]+)\}\}/my($t,$u)=($1,$2);if($u=~m{^#(t-[\w-]+)$}){"<a href=\"#\" data-tab=\"$1\">$t<\/a>"}else{$u=~s{^n:}{https:\/\/app.notion.com\/p\/};"<a href=\"$u\" target=\"_blank\" rel=\"noopener noreferrer\">$t<\/a>"}/ge;
' > ../index.html
if grep -q '{{' ../index.html; then echo "unexpanded link"; grep -o '{{[^}]*}}' ../index.html | head; fi
if grep -q '@@[a-z0-9_]*@@' ../index.html; then echo "UNFILLED FACT"; grep -o '@@[a-z0-9_]*@@' ../index.html | sort | uniq -c; fi
ED=$(printf '\342\200\224')  # the em-dash character, written as bytes so this file contains none
if grep -q "$ED" ../index.html; then echo "EM DASH FOUND"; grep -n -o ".\{30\}$ED.\{30\}" ../index.html | head; fi
wc -c ../index.html
