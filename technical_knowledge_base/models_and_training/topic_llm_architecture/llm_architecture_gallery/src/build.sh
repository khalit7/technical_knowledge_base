#!/bin/sh
R=$(git -C "$(dirname "$0")" rev-parse --show-toplevel 2>/dev/null) && [ -x "$R/.venv/bin/python3" ] && PATH="$R/.venv/bin:$PATH"; export LC_ALL=en_US.UTF-8   # pin repo Python (3.12) and locale (glob order): page hashes depend on both
# Assemble ../index.html from parts/. Run with sh or bash.
# Data first: synth/mk_prose.py writes out/prose.json (every computed number of the Reading tab) from out/models6.json and
#   out/design128k.json (synth/read_models.py and synth/design128k.py, run by hand: see README). gen_data.py (the survey) is run by hand too.
# HTML: 01_head, 02_split, 10_header, 20_read_*.html (the Reading tab, the synthesis), then 3x_tab_*.html in byte order
#   (30_tab_gal_*: Models compared, the old survey; 31 Decode a config; 32 Every model in a table; 39 Further reading).
# JS: every *.js in parts/ in byte order, each in its own <script>, 99_js_tabs.js last.
# Passes: [[Ln]] becomes a badge linking lesson n; {{text|url}} a link (n:<notion id>, #t-<tab>, https://...);
#   @@key@@ a number from out/prose.json; RT_READ the reading time.
cd "$(dirname "$0")" || exit 1
python3 synth/mk_prose.py >/dev/null || exit 1
P=parts
reads=$(ls $P/20_read_*.html | LC_ALL=C sort)
tabs=$(ls $P/3*_tab_*.html | LC_ALL=C sort)
js=$(ls $P/*.js | LC_ALL=C sort)
{ cat $P/01_head.html $P/02_split.html $P/10_header.html
  for f in $reads; do cat "$f"; done
  for f in $tabs; do cat "$f"; done
  echo '<div id="jsErr" hidden style="margin:12px 0;padding:10px 12px;border:1px solid #c2703a;border-radius:8px;font:13px/1.5 ui-monospace,Menlo,monospace;white-space:pre-wrap"></div>'
  cat $P/05z_errbox.js.html
  for f in $js; do [ "$(basename "$f")" = 99_js_tabs.js ] && continue; echo "<script>/* $(basename "$f") */"; cat "$f"; echo '</script>'; done
  echo "<script>/* 99_js_tabs.js */"; cat $P/99_js_tabs.js; echo '</script>'
  echo '</body></html>'; } | perl -CSD -pe '
BEGIN{%L=(0=>"3fd5c17b0d0d8172b490dc9f9ac281df",1=>"3c65c17b0d0d817187bcd94a1b0f15ea",2=>"3fd5c17b0d0d8174980ddde4a20c7b3c",3=>"43e5c17b0d0d8195ae92def265ccd2c1",4=>"3fd5c17b0d0d8163b50dc5e9d9240e89",5=>"3c65c17b0d0d81a5b7c9e578fcdfac00",6=>"3fd5c17b0d0d8120859ecc2d0236e846",7=>"3fd5c17b0d0d81059ee1ce20c0326dc5",8=>"3fd5c17b0d0d81fda06bf955af7c2b58",9=>"3fd5c17b0d0d8142bc9ecac1fc366966",10=>"43f5c17b0d0d812ea8b1df0b6af2047f",11=>"3fd5c17b0d0d8105b616c17c1439f766",12=>"43f5c17b0d0d8121922ccd969933939a",13=>"43f5c17b0d0d8134be5ce8ae8ff43298")}
s/\[\[L(\d+)\]\]/"<a class=\"ls\" href=\"https:\/\/app.notion.com\/p\/$L{$1}\" target=\"_blank\" rel=\"noopener noreferrer\" title=\"lesson $1\">L$1<\/a>"/ge;' | perl -CSD -pe '
s/\{\{([^|{}]+)\|([^{}]+)\}\}/my($t,$u)=($1,$2);if($u=~m{^#(t-[\w-]+)$}){"<a href=\"#\" data-tab=\"$1\">$t<\/a>"}else{$u=~s{^n:}{https:\/\/app.notion.com\/p\/};"<a href=\"$u\" target=\"_blank\" rel=\"noopener noreferrer\">$t<\/a>"}/ge;
' > ../index.html
python3 - <<'PY' || exit 1
import json,re
s=open('../index.html').read();P=json.load(open('out/prose.json'))
miss=sorted(set(k for k in re.findall(r'@@(\w+)@@',s) if k not in P))
if miss: raise SystemExit('no recorded number for '+', '.join(miss))
s=re.sub(r'@@(\w+)@@',lambda m:P[m.group(1)],s)
def rt(a,b):
    r=re.sub(r'<script.*?</script>|<style.*?</style>|<svg.*?</svg>','',s[s.index(a):s.index(b)],flags=re.S)
    det=' '.join(re.findall(r'<details.*?</details>',r,flags=re.S));r=re.sub(r'<details.*?</details>',' ',r,flags=re.S)
    return len(re.sub(r'<[^>]+>',' ',r).split()),len(re.sub(r'<[^>]+>',' ',det).split())
w,dw=rt('id="t-read"','id="t-gal"')
s=s.replace('RT_READ','%d min, plus %d in closed asides'%(round(w/230),round(dw/230)))
open('../index.html','w').write(s)
print('reading words',w,round(w/230),'closed',dw,round(dw/230))
PY
if grep -q '{{' ../index.html; then echo "unexpanded link"; grep -o '{{[^}]*}}' ../index.html | head; fi
if grep -q '\[\[L' ../index.html; then echo "unexpanded badge"; fi
if grep -q '@@' ../index.html; then echo "UNFILLED NUMBER"; grep -o '@@[^@]*@@' ../index.html | head -40; fi
D=$(printf '\342\200\224'); if grep -q "$D" ../index.html; then echo "EM DASH FOUND"; grep -n -o ".\{30\}$D.\{30\}" ../index.html | head; fi
wc -c ../index.html
