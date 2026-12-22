#!/bin/sh
R=$(git -C "$(dirname "$0")" rev-parse --show-toplevel 2>/dev/null) && [ -x "$R/.venv/bin/python3" ] && PATH="$R/.venv/bin:$PATH"; export LC_ALL=en_US.UTF-8   # pin repo Python (3.12) and locale (glob order): page hashes depend on both
# Assemble ../index.html from parts/. HTML: 01_head, 02_split, 10_header (title, tab bar, the Reading tab's opening tag), 20_read_*,
#   then 3*_tab_* (30 Advanced, 31 Serving simulator, 32 Engine bench, 33 Capacity planner, 39 Further reading). JS: every parts/*.js in name order, 99 last.
# [w:key] is a sentence or number of ../worked.json's "t" (worked.py writes them: the fp8 rate and all that follows from it).
# Lesson links: [[L5]] reads "lesson 5"; [[L5#sl-knee|text]] reads "text". Others: {{text|url}}, url may be n:<notion id> or #t-<tab>.
cd "$(dirname "$0")" || exit 1
P=parts
RT=$(cat reading_time.txt)
{ cat $P/01_head.html $P/02_split.html $P/10_header.html
  for f in $P/20_read_*.html $P/3*_tab_*.html; do cat "$f"; done
  echo '<div id="jsErr" hidden style="margin:12px 0;padding:10px 12px;border:1px solid #c2703a;border-radius:8px;font:13px/1.5 ui-monospace,Menlo,monospace;white-space:pre-wrap"></div>'
  cat $P/05z_errbox.js.html
  for f in $P/*.js; do [ "$(basename "$f")" = 99_js_tabs.js ] && continue; echo "<script>/* $(basename "$f") */"; cat "$f"; echo '</script>'; done
  echo "<script>/* 99_js_tabs.js */"; cat $P/99_js_tabs.js; echo '</script>'
  echo '</body></html>'; } | perl -MJSON::PP -pe '
BEGIN{open F,"<worked.json";local $/;$W=JSON::PP->new->utf8->decode(<F>)->{t}}
s/\[w:(\w+)\]/exists $W->{$1}?do{my $x=$W->{$1};utf8::encode($x);$x}:"UNKNOWN [w:$1"/ge;' | RT="$RT" perl -CSDA -pe '
BEGIN{%L=(0=>"3c65c17b0d0d81c08b3bc95ff45c7b13",1=>"43c5c17b0d0d814783d4fede93e19fc0",2=>"3c65c17b0d0d8115bafcda29a2c7086e",3=>"43c5c17b0d0d814e9431da6e8c3da86e",4=>"3c65c17b0d0d819db53bd2c48909e5b2",5=>"43d5c17b0d0d813ab471d67513b22d55",6=>"3c65c17b0d0d8113b976d8bcaf2c0722",7=>"3c65c17b0d0d81e691e4ce9f9b5d1fad",8=>"43d5c17b0d0d810293f7e8661353abad",9=>"3c65c17b0d0d81f7a144fe25d799e811",10=>"3f35c17b0d0d81e086fde85940ebac1c",11=>"3c65c17b0d0d8170bd7cdf47af0ec07b",12=>"3f35c17b0d0d818aa406da1f7a784c62")}
s/READING_TIME/$ENV{RT}/;s/\[\[L(\d+)(#[\w-]+)?(?:\|([^\]]+))?\]\]/my($k,$a,$t)=($1,$2\/\/"",$3\/\/"lesson $1");"<a class=\"ls\" href=\"https:\/\/app.notion.com\/p\/$L{$k}$a\" target=\"_blank\" rel=\"noopener noreferrer\">$t<\/a>"/ge;' | perl -CSD -pe '
s/\{\{([^|{}]+)\|([^{}]+)\}\}/my($t,$u)=($1,$2);if($u=~m{^#(t-[\w-]+)$}){"<a href=\"#\" data-tab=\"$1\">$t<\/a>"}else{$u=~s{^n:}{https:\/\/app.notion.com\/p\/};"<a href=\"$u\" target=\"_blank\" rel=\"noopener noreferrer\">$t<\/a>"}/ge;
' > ../index.html
for m in '{{' '\[\[L' '\[w:'; do if grep -q "$m" ../index.html; then echo "unexpanded $m"; grep -o "$m.\{40\}" ../index.html | head -5; fi; done
ED=$(printf '\342\200\224')  # the em-dash character, written as bytes so this file contains none
if grep -q "$ED" ../index.html; then echo "EM DASH FOUND"; grep -n -o ".\{30\}$ED.\{30\}" ../index.html | head; fi
wc -c ../index.html
