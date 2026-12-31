#!/bin/bash
R=$(git -C "$(dirname "$0")" rev-parse --show-toplevel 2>/dev/null) && [ -x "$R/.venv/bin/python3" ] && PATH="$R/.venv/bin:$PATH"; export LC_ALL=en_US.UTF-8   # pin repo Python (3.12) and locale (glob order): page hashes depend on both
# Assemble ../index.html from parts/ (rebuilt as lesson 9 of the data curation course, 2026-12-28).
# HTML: 01_head, 02_split, 03_l9_css (the lesson's CSS), 04_dg_css (the old Reading CSS rescoped to #t-adv), 10_header,
# 20_read_*.html (the lesson), 35_tab_adv_a (new Advanced sections), 36_tab_adv_old and 37_tab_adv_l10 (the old page's sections,
# written by lesson/make_adv.py from old/parts/), 38_tab_dgcc (Contamination checker), 39_tab_more (Further reading).
# JS: data/dg_data.json as window.DG (the old page's data), then the parts in byte order: 2x_ the lesson's data and figures,
# then the course world's world_data.js and world_draw.js (read only, ../../src/world), then 3x_ and 4x_ (old scripts), 99_ last.
# Prose numbers are written @@key@@ and filled from data/facts.json (old page) and lesson/facts_l9.json (this lesson's runs,
# written by lesson/make_data.py); an unfilled key is reported.
# Links: {{text|url}}; url may be n:<notion id> (a Notion page, rewritten to the site by build_site.py) or #t-<tab> (switches tab).
cd "$(dirname "$0")" || exit 1
P=parts; WD=../../src/world
reads=$(ls $P/20_read_*.html 2>/dev/null | LC_ALL=C sort)
tabs=$(ls $P/3*_tab_*.html 2>/dev/null | LC_ALL=C sort)
js=$(ls $P/*.js 2>/dev/null | LC_ALL=C sort)
{ cat $P/01_head.html $P/02_split.html $P/03_l9_css.html $P/04_dg_css.html $P/10_header.html
  for f in $reads; do cat "$f"; done
  for f in $tabs; do cat "$f"; done
  echo '<div id="jsErr" hidden style="margin:12px 0;padding:10px 12px;border:1px solid #c2703a;border-radius:8px;font:13px/1.5 ui-monospace,Menlo,monospace;white-space:pre-wrap"></div>'
  cat $P/05z_errbox.js.html
  printf '<script>/* data/dg_data.json */\nwindow.DG='; cat data/dg_data.json; printf ';\n</script>\n'
  world_done=
  for f in $js; do b=$(basename "$f"); [ "$b" = 99_js_tabs.js ] && continue
    case "$b" in 2*) ;; *) if [ -z "$world_done" ]; then world_done=1; for g in world_data.js world_draw.js; do echo "<script>/* world/$g */"; cat $WD/$g; echo '</script>'; done; fi;; esac
    echo "<script>/* $b */"; cat "$f"; echo '</script>'; done
  echo "<script>/* 99_js_tabs.js */"; cat $P/99_js_tabs.js; echo '</script>'
  echo '</div></body></html>'; } | perl -CSD -MJSON::PP -pe '
BEGIN{local $/;my $F1;open(my $fh,"<","data/facts.json") or die;$F=JSON::PP->new->utf8(0)->decode(<$fh>);close $fh;
 if(open(my $g,"<","lesson/facts_l9.json")){my $G=JSON::PP->new->utf8(0)->decode(<$g>);$F->{$_}=$G->{$_} for keys %$G;}}
s/\@\@([A-Za-z0-9_]+)\@\@/exists $F->{$1}?$F->{$1}:"\@\@$1\@\@"/ge;
s/\{\{([^|{}]+)\|([^{}]+)\}\}/my($t,$u)=($1,$2);if($u=~m{^#(t-[\w-]+)$}){"<a href=\"#\" data-tab=\"$1\">$t<\/a>"}else{$u=~s{^n:}{https:\/\/app.notion.com\/p\/};"<a href=\"$u\" target=\"_blank\" rel=\"noopener noreferrer\">$t<\/a>"}/ge;
' > ../index.html
if grep -q '{{' ../index.html; then echo "unexpanded link"; grep -o '{{[^}]*}}' ../index.html | head; fi
if grep -q '@@[A-Za-z0-9_]*@@' ../index.html; then echo "UNFILLED FACT"; grep -o '@@[A-Za-z0-9_]*@@' ../index.html | sort | uniq -c; fi
ED=$(printf '\342\200\224')  # the em-dash character, written as bytes so this file contains none
if grep -q "$ED" ../index.html; then echo "EM DASH FOUND"; grep -n -o ".\{30\}$ED.\{30\}" ../index.html | head; fi
wc -c ../index.html
