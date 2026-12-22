#!/bin/sh
R=$(git -C "$(dirname "$0")" rev-parse --show-toplevel 2>/dev/null) && [ -x "$R/.venv/bin/python3" ] && PATH="$R/.venv/bin:$PATH"; export LC_ALL=en_US.UTF-8   # pin repo Python (3.12) and locale (glob order): page hashes depend on both
# Assemble ../index.html from parts/.
# HTML order: 01_head, 02_split (the split layout), 10_header (title, tab bar, the Reading tab's opening tag and styles), 20_read_*.html,
#   then 3*_tab_*.html (30 Advanced, 31 Scale simulator, 32 Numbers to know, 33 Case files, 39 Further reading).
# JS: the course's world figures (../../src/world, read only) first, then every *.js in parts/ in file-name order, each in its own <script>;
#   99_js_tabs.js (the tab wiring) last. The hidden #jsErr box and the error handler (05z_errbox.js.html) come before the scripts.
# Lesson links: [[L5]] and [[L5#lq-knee]] become a link that reads "lesson 5"; [[L5#lq-knee|text]] reads "text".
# Other links: {{text|url}} becomes an external link (new tab); url may be n:<notion id> or #t-<tab>.
cd "$(dirname "$0")" || exit 1
P=parts
WD=../../src/world
{ cat $P/01_head.html $P/02_split.html $P/10_header.html
  for f in $P/20_read_*.html $P/3*_tab_*.html; do cat "$f"; done
  echo '<div id="jsErr" hidden style="margin:12px 0;padding:10px 12px;border:1px solid #c2703a;border-radius:8px;font:13px/1.5 ui-monospace,Menlo,monospace;white-space:pre-wrap"></div>'
  cat $P/05z_errbox.js.html
  echo "<script>/* world: world_draw.js */"; cat $WD/world_draw.js; echo '</script>'
  for f in $P/*.js; do [ "$(basename "$f")" = 99_js_tabs.js ] && continue; echo "<script>/* $(basename "$f") */"; cat "$f"; echo '</script>'; done
  echo "<script>/* 99_js_tabs.js */"; cat $P/99_js_tabs.js; echo '</script>'
  echo '</body></html>'; } | perl -CSD -pe '
BEGIN{%L=(0=>"3c65c17b0d0d81048ae0dd14ac399b4d",1=>"3c65c17b0d0d8190ade6c34e8f653e79",2=>"43d5c17b0d0d814589b9c615e4503d7e",3=>"3c65c17b0d0d81548848e2ebdd2f63ee",4=>"3ef5c17b0d0d817b99a0ff9701ff30cd",5=>"43c5c17b0d0d817aa6dde057a267d521",6=>"3ef5c17b0d0d81458291d55d7443700c",7=>"3ef5c17b0d0d81aebf91df927f215b6e",8=>"43e5c17b0d0d81a98a3febbb84097498",9=>"3c65c17b0d0d8115bc45c31d915b4d33",10=>"43e5c17b0d0d810ba58cc239ba6e5361",11=>"3ef5c17b0d0d8152b8dececf34196174",12=>"3ef5c17b0d0d811e8490c54dd42c2b9b",13=>"3c65c17b0d0d8117b057dc2586836ec8",14=>"3ef5c17b0d0d81c3b211d75127ef5ded")}
s/\[\[L(\d+)(#[\w-]+)?(?:\|([^\]]+))?\]\]/my($k,$a,$t)=($1,$2\/\/"",$3\/\/"lesson $1");"<a class=\"ls\" href=\"https:\/\/app.notion.com\/p\/$L{$k}$a\" target=\"_blank\" rel=\"noopener noreferrer\">$t<\/a>"/ge;' | perl -CSD -pe '
s/\{\{([^|{}]+)\|([^{}]+)\}\}/my($t,$u)=($1,$2);if($u=~m{^#(t-[\w-]+)$}){"<a href=\"#\" data-tab=\"$1\">$t<\/a>"}else{$u=~s{^n:}{https:\/\/app.notion.com\/p\/};"<a href=\"$u\" target=\"_blank\" rel=\"noopener noreferrer\">$t<\/a>"}/ge;
' > ../index.html
for m in '{{' '\[\[L'; do if grep -q "$m" ../index.html; then echo "unexpanded $m"; grep -o "$m.\{40\}" ../index.html | head -5; fi; done
ED=$(printf '\342\200\224')  # the em-dash character, written as bytes so this file contains none
if grep -q "$ED" ../index.html; then echo "EM DASH FOUND"; grep -n -o ".\{30\}$ED.\{30\}" ../index.html | head; fi
wc -c ../index.html
