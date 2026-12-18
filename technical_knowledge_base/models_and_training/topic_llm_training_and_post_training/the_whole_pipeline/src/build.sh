#!/bin/sh
R=$(git -C "$(dirname "$0")" rev-parse --show-toplevel 2>/dev/null) && [ -x "$R/.venv/bin/python3" ] && PATH="$R/.venv/bin:$PATH"; export LC_ALL=en_US.UTF-8   # pin repo Python (3.12) and locale (glob order): page hashes depend on both
# Assemble ../index.html from parts/. Copy this file to <page folder>/src/build.sh; it needs no edits for the standard layout.
# What to change for a new page: nothing here unless the layout differs. Set the <title> in parts/01_head.html,
# the storage key in parts/99_js_tabs.js, and add a tex2mathml pass (below, commented) only if the page has LaTeX.
# HTML order: 01_head, 10_header (title and tab bar), 20_read.html if present, then 20_read_*.html (Reading tab, byte order:
#   name the first part 20_read_a.html and the closing part 20_read_z.html), then 3*_tab_*.html (one group per tab, file-name order).
# A part may carry its own <style>; a tab's CSS is scoped under its tab id (#t-<tab> ...).
# JS: every *.js in parts/ in file-name order, each in its own <script> so one failing part cannot stop the others;
#   99_js_tabs.js (the tab wiring) last. The hidden #jsErr box and the error handler (05z_errbox.js.html) come before the scripts.
# Links: {{text|url}} becomes an external link (new tab); url may be n:<notion id> (a Notion page) or #t-<tab> (switches tab).
#   Plain <a> tags pass through untouched.
# Never put a literal backslash-n through echo here; keep such snippets in part files and cat them.
cd "$(dirname "$0")" || exit 1
P=parts
WD=../../src/world   # the course world: its world_draw.js is included before the parts' scripts
reads=$(ls $P/20_read_*.html 2>/dev/null | LC_ALL=C sort)
tabs=$(ls $P/3*_tab_*.html 2>/dev/null | LC_ALL=C sort)
js=$(ls $P/*.js 2>/dev/null | LC_ALL=C sort)
{ cat $P/01_head.html
  [ -f $P/02_split.html ] && cat $P/02_split.html
  cat $P/10_header.html
  [ -f $P/20_read.html ] && cat $P/20_read.html
  for f in $reads; do cat "$f"; done
  for f in $tabs; do cat "$f"; done
  echo '<div id="jsErr" hidden style="margin:12px 0;padding:10px 12px;border:1px solid #c2703a;border-radius:8px;font:13px/1.5 ui-monospace,Menlo,monospace;white-space:pre-wrap"></div>'
  cat $P/05z_errbox.js.html
  echo "<script>/* world_draw.js (the course world's shared figures, WD=../../src/world) */"; cat $WD/world_draw.js; echo '</script>'
  for f in $js; do [ "$(basename "$f")" = 99_js_tabs.js ] && continue; echo "<script>/* $(basename "$f") */"; cat "$f"; echo '</script>'; done
  echo "<script>/* 99_js_tabs.js */"; cat $P/99_js_tabs.js; echo '</script>'
  echo '</body></html>'; } | perl -CSD -pe '
BEGIN{%L=(0=>"3c65c17b0d0d81b6876ee72b7056793b",1=>"4385c17b0d0d817e9dfdc0b66d44be70",2=>"4385c17b0d0d810cacc8c9989902ef54",3=>"4385c17b0d0d8168ae36d083fc7054d8",4=>"4385c17b0d0d815ab964dac30e4d3e1d",5=>"3c65c17b0d0d8103a916c4824abbd82e",6=>"4385c17b0d0d81dfbea8f0adfb65d515",7=>"3c65c17b0d0d814f82cffd0d5c0dd5ba",8=>"4395c17b0d0d8180a0efc2bf2b23e1d2",9=>"3c65c17b0d0d81eba08eef56b3e3b4eb",10=>"3c65c17b0d0d81d5bed7e608d4061c7a",11=>"4395c17b0d0d8162bf4dd866c1e2fd57",12=>"3c65c17b0d0d8196a6f1f29a817aa974",13=>"3c65c17b0d0d817b8f41ff66fba4cd0e",14=>"3c65c17b0d0d81efa2a8c3b3b623eb09",R8=>"3c65c17b0d0d818c9bcff7177325fe56")}
s/\[\[(?:L(\d+)|(R8))\]\]/my $k=defined($1)?$1:$2;my $t=($k eq "R8")?"RL L8":"L$k";"<a class=\"ls\" href=\"https:\/\/app.notion.com\/p\/$L{$k}\" target=\"_blank\" rel=\"noopener noreferrer\" title=\"".(($k eq "R8")?"RL lesson 8":"lesson $k")."\">$t<\/a>"/ge;' | perl -CSD -pe '
s/\{\{([^|{}]+)\|([^{}]+)\}\}/my($t,$u)=($1,$2);if($u=~m{^#(t-[\w-]+)$}){"<a href=\"#\" data-tab=\"$1\">$t<\/a>"}else{$u=~s{^n:}{https:\/\/app.notion.com\/p\/};"<a href=\"$u\" target=\"_blank\" rel=\"noopener noreferrer\">$t<\/a>"}/ge;
' > ../index.html
# LaTeX pages only: convert \( \) and \[ \] to MathML at build time (fails loudly on a bad formula).
# R=$(git rev-parse --show-toplevel); node "$R/html_utils/tex2mathml.mjs" < ../index.html > ../index.tmp && mv ../index.tmp ../index.html
if grep -q '{{' ../index.html; then echo "unexpanded link"; grep -o '{{[^}]*}}' ../index.html | head; fi
ED=$(printf '\342\200\224')  # the em-dash character, written as bytes so this file contains none
if grep -q "$ED" ../index.html; then echo "EM DASH FOUND"; grep -n -o ".\{30\}$ED.\{30\}" ../index.html | head; fi
wc -c ../index.html
