#!/bin/bash
R=$(git -C "$(dirname "$0")" rev-parse --show-toplevel 2>/dev/null) && [ -x "$R/.venv/bin/python3" ] && PATH="$R/.venv/bin:$PATH"; export LC_ALL=en_US.UTF-8   # pin repo Python (3.12) and locale (glob order): page hashes depend on both
# Assemble ../index.html from parts/ (lesson 10 of the data curation course, built 2026-12-28 by dc-l10).
# HTML: 01_head, 02_split (template), 03_pl_css (this page's CSS), 04_old_css (the old pages' styles, scoped to #t-adv),
# 10_header, 20_read_*.html (Reading tab), 3x_tab_*.html (Advanced, Further reading).
# JS: every *.js part in byte order, each in its own <script>, 99_js_tabs.js last.
#   22_js_pl_data.js is written by data/make_page_data.py from data/facts.json and data/figs.json (do not edit by hand);
#   4x_js_old_*.js are the old pages' scripts, copied by old/make_old.py (do not edit by hand).
# Prose numbers are written @@key@@ and filled from data/facts.json (written by data/make_facts.py from the lesson's
# outputs in data/out/); an unfilled key is reported and fails the build.
# Links: {{text|url}} becomes an external link (new tab); url may be n:<notion id> (a Notion page) or #t-<tab> (switches tab).
cd "$(dirname "$0")" || exit 1
P=parts
python3 -B data/make_page_data.py || exit 1
reads=$(ls $P/20_read_*.html 2>/dev/null | LC_ALL=C sort)
tabs=$(ls $P/3*_tab_*.html 2>/dev/null | LC_ALL=C sort)
js=$(ls $P/*.js 2>/dev/null | LC_ALL=C sort)
{ cat $P/01_head.html $P/02_split.html $P/03_pl_css.html
  [ -f $P/04_old_css.html ] && cat $P/04_old_css.html
  cat $P/10_header.html
  for f in $reads; do cat "$f"; done
  for f in $tabs; do cat "$f"; done
  echo '<div id="jsErr" hidden style="margin:12px 0;padding:10px 12px;border:1px solid #c2703a;border-radius:8px;font:13px/1.5 ui-monospace,Menlo,monospace;white-space:pre-wrap"></div>'
  cat $P/05z_errbox.js.html
  for f in $js; do b=$(basename "$f"); [ "$b" = 99_js_tabs.js ] && continue; echo "<script>/* $b */"; cat "$f"; echo '</script>'; done
  echo "<script>/* 99_js_tabs.js */"; cat $P/99_js_tabs.js; echo '</script>'
  echo '</body></html>'; } | perl -CSD -MJSON::PP -pe '
BEGIN{local $/;open(my $fh,"<","data/facts.json") or die "no data/facts.json";$F=JSON::PP->new->utf8(0)->decode(<$fh>);close $fh;}
s/\@\@([a-z0-9_]+)\@\@/exists $F->{$1}?$F->{$1}:"\@\@$1\@\@"/ge;
s/\{\{([^|{}]+)\|([^{}]+)\}\}/my($t,$u)=($1,$2);if($u=~m{^#(t-[\w-]+)$}){"<a href=\"#\" data-tab=\"$1\">$t<\/a>"}else{$u=~s{^n:}{https:\/\/app.notion.com\/p\/};"<a href=\"$u\" target=\"_blank\" rel=\"noopener noreferrer\">$t<\/a>"}/ge;
' > ../index.html
rc=0
if grep -q '{{' ../index.html; then echo "unexpanded link"; grep -o '{{[^}]*}}' ../index.html | head; rc=1; fi
if grep -q '@@[a-z0-9_]*@@' ../index.html; then echo "UNFILLED FACT"; grep -o '@@[a-z0-9_]*@@' ../index.html | sort | uniq -c; rc=1; fi
ED=$(printf '\342\200\224')  # the em-dash character, written as bytes so this file contains none
if grep -q "$ED" ../index.html; then echo "EM DASH FOUND"; grep -n -o ".\{30\}$ED.\{30\}" ../index.html | head; rc=1; fi
wc -c ../index.html
exit $rc
