#!/bin/bash
R=$(git -C "$(dirname "$0")" rev-parse --show-toplevel 2>/dev/null) && [ -x "$R/.venv/bin/python3" ] && PATH="$R/.venv/bin:$PATH"; export LC_ALL=en_US.UTF-8   # pin repo Python (3.12) and locale (glob order): page hashes depend on both
# Assemble ../index.html from parts/ (the template's scheme). This page adds: 03_rw_css.html (its CSS); 04_pd_old_css.html and
# the 36_tab_adv_b..g parts and 40..48 scripts, written by old/copy_old.py from the earlier pages at git HEAD (Advanced A1 to A7);
# data/make_page_js.py (RW_OUT=<dir> reads another output folder, e.g. dummy data for a layout check), which writes parts/22_js_rw_data.js (window.RWD) from data/out/*.json (stdlib).
# Numbers of the copied sections are written @@key@@ and filled from data/old_facts.json (the earlier page's facts).
# Links: {{text|url}} becomes an external link (new tab); url may be n:<notion id> (a Notion page) or #t-<tab> (switches tab).
cd "$(dirname "$0")" || exit 1
P=parts
python3 -B data/make_page_js.py || exit 1
reads=$(ls $P/20_read_*.html 2>/dev/null | LC_ALL=C sort)
tabs=$(ls $P/3*_tab_*.html 2>/dev/null | LC_ALL=C sort)
js=$(ls $P/*.js 2>/dev/null | LC_ALL=C sort)
{ cat $P/01_head.html $P/02_split.html $P/03_rw_css.html $P/04_pd_old_css.html $P/10_header.html
  for f in $reads; do cat "$f"; done
  for f in $tabs; do cat "$f"; done
  echo '<div id="jsErr" hidden style="margin:12px 0;padding:10px 12px;border:1px solid #c2703a;border-radius:8px;font:13px/1.5 ui-monospace,Menlo,monospace;white-space:pre-wrap"></div>'
  cat $P/05z_errbox.js.html
  for f in $js; do b=$(basename "$f"); [ "$b" = 99_js_tabs.js ] && continue
    echo "<script>/* $b */"; cat "$f"; echo '</script>'; done
  echo "<script>/* 99_js_tabs.js */"; cat $P/99_js_tabs.js; echo '</script>'
  echo '</body></html>'; } | perl -CSD -MJSON::PP -pe '
BEGIN{local $/;open(my $fh,"<","data/old_facts.json") or die;$F=JSON::PP->new->utf8(0)->decode(<$fh>);open(my $gh,"<",($ENV{RW_OUT}||"data/out")."/rw_facts.json") or die;$G=JSON::PP->new->utf8(1)->decode(<$gh>);}
s/\@\@([a-z0-9_]+)\@\@/exists $F->{$1}?$F->{$1}:"\@\@$1\@\@"/ge;
s/%%([a-z0-9_]+)%%/exists $G->{$1}?$G->{$1}:"%%$1%%"/ge;
s/\{\{([^|{}]+)\|([^{}]+)\}\}/my($t,$u)=($1,$2);if($u=~m{^#(t-[\w-]+)$}){"<a href=\"#\" data-tab=\"$1\">$t<\/a>"}else{$u=~s{^n:}{https:\/\/app.notion.com\/p\/};"<a href=\"$u\" target=\"_blank\" rel=\"noopener noreferrer\">$t<\/a>"}/ge;
' > ../index.html
if grep -q '{{' ../index.html; then echo "unexpanded link"; grep -o '{{[^}]*}}' ../index.html | head; fi
if grep -q '@@[a-z0-9_]*@@' ../index.html; then echo "UNFILLED FACT"; grep -o '@@[a-z0-9_]*@@' ../index.html | sort | uniq -c; fi
if grep -q '%%[a-z0-9_]*%%' ../index.html; then echo "UNFILLED RUN NUMBER"; grep -o '%%[a-z0-9_]*%%' ../index.html | sort | uniq -c | tr '\n' ' '; echo; fi
c=$(grep -o PENDING ../index.html | wc -l); [ "$c" -gt 0 ] && echo "PENDING: $c run results not filled yet (data/out has no run output for them)"
ED=$(printf '\342\200\224')  # the em-dash character, written as bytes so this file contains none
if grep -q "$ED" ../index.html; then echo "EM DASH FOUND"; grep -n -o ".\{30\}$ED.\{30\}" ../index.html | head; fi
wc -c ../index.html
