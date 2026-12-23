#!/bin/sh
R=$(git -C "$(dirname "$0")" rev-parse --show-toplevel 2>/dev/null) && [ -x "$R/.venv/bin/python3" ] && PATH="$R/.venv/bin:$PATH"; export LC_ALL=en_US.UTF-8   # pin repo Python (3.12) and locale (glob order): page hashes depend on both
# Assemble ../index.html from parts/.
# HTML: 01_head, 02_split (template), 10_header (title, place, subtitle), 11_strip (the four parts, generated), 12_tabs (the tab bar),
# 20_read_*.html (Reading tab: lesson 0 of the course; b_cards, d_ninth and v_map are generated), then 3*_tab_*.html
# (39 Further reading; since 2026-12-22 the Training lab and When training goes wrong are tabs of lesson 11, the page before the course and Defaults across models are tabs of lesson 15).
# JS: the course's shared drawings (world/world_draw.js), then every *.js in parts/ in file-name order, each in its own <script>, 99_js_tabs.js (the tab wiring) last.
# @@file@@ in a part is replaced by lesson0/file (the page's code and its printed output, so the page shows what ran).
# Links may be written {{text|url}} (url may be n:<notion id>, or #t-<tab> for a link to a tab); plain <a> tags pass through.
cd "$(dirname "$0")" || exit 1
node lesson0/make_static.mjs || exit 1
P=parts
reads=$(ls $P/20_read_*.html | LC_ALL=C sort); tabs=$(ls $P/3*_tab_*.html | LC_ALL=C sort); js=$(ls $P/*.js | LC_ALL=C sort)
{ cat $P/01_head.html $P/02_split.html $P/10_header.html $P/11_strip.html $P/12_tabs.html
  for f in $reads $tabs; do cat "$f"; done
  echo '<div id="jsErr" hidden style="margin:12px 0;padding:10px 12px;border:1px solid #c2703a;border-radius:8px;font:13px/1.5 ui-monospace,Menlo,monospace;white-space:pre-wrap"></div>'
  cat $P/05z_errbox.js.html
  WD=world
  for f in $WD/world_draw.js; do echo "<script>/* world: $(basename "$f") */"; cat "$f"; echo '</script>'; done
  for f in $js; do [ "$(basename "$f")" = 99_js_tabs.js ] && continue; echo "<script>/* $(basename "$f") */"; cat "$f"; echo '</script>'; done
  echo "<script>/* 99_js_tabs.js */"; cat $P/99_js_tabs.js; echo '</script>'
  echo '</body></html>'; } | perl -CSD -pe '
s/@@([\w.]+)@@/my $f="lesson0\/$1";open(my $h,"<:utf8",$f) or die "$f";local $\/;my $t=<$h>;$t=~s{&}{&amp;}g;$t=~s{<}{&lt;}g;$t=~s{>}{&gt;}g;$t=~s{\s+$}{};$t/ge;
s/\{\{([^|{}]+)\|([^{}]+)\}\}/my($t,$u)=($1,$2);if($u=~m{^#(t-[\w-]+)$}){"<a href=\"#\" data-tab=\"$1\">$t<\/a>"}else{$u=~s{^n:}{https:\/\/app.notion.com\/p\/};"<a href=\"$u\" target=\"_blank\" rel=\"noopener noreferrer\">$t<\/a>"}/ge;
' > ../index.html
if grep -q '{{' ../index.html; then echo "unexpanded link"; grep -o '{{[^}]*}}' ../index.html | head; fi
ED=$(printf '\342\200\224')  # the em-dash character, written as bytes so this file contains none
if grep -q "$ED" ../index.html; then echo "EM DASH FOUND"; grep -n -o ".\{30\}$ED.\{30\}" ../index.html | head; fi
wc -c ../index.html
