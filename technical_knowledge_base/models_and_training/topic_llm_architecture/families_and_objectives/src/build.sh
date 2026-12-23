#!/bin/sh
R=$(git -C "$(dirname "$0")" rev-parse --show-toplevel 2>/dev/null) && [ -x "$R/.venv/bin/python3" ] && PATH="$R/.venv/bin:$PATH"; export LC_ALL=en_US.UTF-8   # pin repo Python (3.12) and locale (glob order): page hashes depend on both
# Assemble ../index.html from parts/. Run with bash.
# Data first: lab/make_page_data.py writes parts/22_js_fo_0data.js (window.FOD, the Advanced tab's numbers: the older page);
# lesson11/make_l11_data.py writes parts/22_js_l11_data.js (window.L11D, the lesson's figures) and lesson11/out/prose.json (every @@key@@ in the text).
# HTML: 01_head, 02_split, 10_header (title and tab bar), 20_read_*.html (the Reading tab: 20_read_a opens it, 20_read_z closes it),
# then 3x_tab_*.html (Advanced, Further reading), in byte order. JS: every *.js in parts/ in byte order, each in its own <script>, 99_js_tabs.js last.
# Links {{text|url}} (n:<notion id>, #t-<tab>, or https://...); then the @@key@@ numbers from prose.json; then the reading time into the header.
cd "$(dirname "$0")" || exit 1
python3 lab/make_page_data.py >/dev/null || exit 1
python3 lesson11/make_l11_data.py || exit 1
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
s/\{\{([^|{}]+)\|([^{}]+)\}\}/my($t,$u)=($1,$2);if($u=~m{^#(t-[\w-]+)$}){"<a href=\"#\" data-tab=\"$1\">$t<\/a>"}else{$u=~s{^n:}{https:\/\/app.notion.com\/p\/};"<a href=\"$u\" target=\"_blank\" rel=\"noopener noreferrer\">$t<\/a>"}/ge;
' > ../index.html
python3 - <<'PY' || exit 1
import json,re
s=open('../index.html').read();P=json.load(open('lesson11/out/prose.json'))
miss=sorted(set(k for k in re.findall(r'@@(\w+)@@',s) if k not in P))
if miss: raise SystemExit('no recorded number for '+', '.join(miss))
s=re.sub(r'@@(\w+)@@',lambda m:P[m.group(1)],s)
def rt(a,b):
    r=re.sub(r'<script.*?</script>|<style.*?</style>|<svg.*?</svg>','',s[s.index(a):s.index(b)],flags=re.S)
    det=' '.join(re.findall(r'<details.*?</details>',r,flags=re.S));r=re.sub(r'<details.*?</details>',' ',r,flags=re.S)
    return len(re.sub(r'<[^>]+>',' ',r).split()),len(re.sub(r'<[^>]+>',' ',det).split())
w,dw=rt('id="t-read"','id="t-adv"');aw,adw=rt('id="t-adv"','id="t-more"')
s=s.replace('RT_READ','%d min, plus %d in closed asides; Advanced tab %d min, plus %d in closed details'%(round(w/230),round(dw/230),round(aw/230),round(adw/230)))
open('../index.html','w').write(s)
print('reading words',w,round(w/230),'closed',dw,round(dw/230),'| advanced words',aw+adw,round((aw+adw)/230))
PY
if grep -q '{{' ../index.html; then echo "unexpanded link"; grep -o '{{[^}]*}}' ../index.html | head; fi
if grep -q '@@' ../index.html; then echo "UNFILLED NUMBER"; grep -o '@@[^@]*@@' ../index.html | head -40; fi
D=$(printf '\342\200\224'); if grep -q "$D" ../index.html; then echo "EM DASH FOUND"; grep -n -o ".\{30\}$D.\{30\}" ../index.html | head; fi
wc -c ../index.html
