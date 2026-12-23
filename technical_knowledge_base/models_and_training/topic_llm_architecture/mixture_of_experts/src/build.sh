#!/bin/sh
R=$(git -C "$(dirname "$0")" rev-parse --show-toplevel 2>/dev/null) && [ -x "$R/.venv/bin/python3" ] && PATH="$R/.venv/bin:$PATH"; export LC_ALL=en_US.UTF-8   # pin repo Python (3.12) and locale (glob order): page hashes depend on both
# Assemble ../index.html from parts/.
# Data first: make_page_data.py writes parts/22_js_mx_0data.js and page_text.json from the recorded outputs in src/.
# Then lesson8/make_l8_data.py writes parts/22_js_l8_data.js (the lesson's figures) and lesson8/out/prose.json (every number in its text).
# HTML: 01_head, 02_split (the split layout template), 10_header (title and tab bar), 20_read_*.html (the Reading tab: lesson 8; 20_read_a opens it,
# 20_read_e closes it), then 30_tab_adv_*.html (the Advanced tab: the older page, whole), 33_tab_calc.html, 39_tab_more.
# JS: the root's Config calculator core (window.CC, used unchanged by the calculator tab), then every *.js in parts/ in
# file-name order, each in its own <script>, 99_js_tabs.js (the tab wiring) last.
# Links {{text|url}} (n:<notion id>, #t-<tab>, or https://...); then fill.py resolves [[...]] placeholders (facts, code refs).
cd "$(dirname "$0")"
python3 make_page_data.py || exit 1
python3 lesson8/make_l8_data.py || exit 1
CC=../../src/parts/33_js_cc_1core.js
reads=$(ls parts/20_read_*.html | LC_ALL=C sort); tabs=$(ls parts/3*_tab_*.html | LC_ALL=C sort); js=$(ls parts/*.js | LC_ALL=C sort)
{ cat parts/01_head.html parts/02_split.html parts/10_header.html
  for f in $reads; do cat "$f"; done
  for f in $tabs; do cat "$f"; done
  echo '<div id="jsErr" hidden style="margin:12px 0;padding:10px 12px;border:1px solid #c2703a;border-radius:8px;font:13px/1.5 ui-monospace,Menlo,monospace;white-space:pre-wrap"></div>'
  cat parts/05z_errbox.js.html
  echo "<script>/* 33_js_cc_1core.js from the root (Topic: llm-architecture Config calculator) */"; cat $CC; echo '</script>'
  for f in $js; do [ "$(basename $f)" = 99_js_tabs.js ] && continue; echo "<script>/* $(basename $f) */"; cat "$f"; echo '</script>'; done
  echo "<script>/* 99_js_tabs.js */"; cat parts/99_js_tabs.js; echo '</script>'
  echo '</body></html>'; } | perl -CSD -pe '
s/\{\{([^|{}]+)\|([^{}]+)\}\}/my($t,$u)=($1,$2);if($u=~m{^#(t-[\w-]+)$}){"<a href=\"#\" data-tab=\"$1\">$t<\/a>"}else{$u=~s{^n:}{https:\/\/app.notion.com\/p\/};"<a href=\"$u\" target=\"_blank\" rel=\"noopener noreferrer\">$t<\/a>"}/ge;
' > ../index.html
python3 fill.py ../index.html $FILL_FLAGS || exit 1
python3 - <<'PY' || exit 1
import json,re
s=open('../index.html').read();P=json.load(open('lesson8/out/prose.json'))
miss=sorted(set(k for k in re.findall(r'@@(\w+)@@',s) if k not in P))
if miss: raise SystemExit('no recorded number for '+', '.join(miss))
s=re.sub(r'@@(\w+)@@',lambda m:P[m.group(1)],s)
def rt(a,b):
    r=re.sub(r'<script.*?</script>|<style.*?</style>|<svg.*?</svg>','',s[s.index(a):s.index(b)],flags=re.S)
    det=' '.join(re.findall(r'<details.*?</details>',r,flags=re.S));r=re.sub(r'<details.*?</details>',' ',r,flags=re.S)
    return len(re.sub(r'<[^>]+>',' ',r).split()),len(re.sub(r'<[^>]+>',' ',det).split())
w,dw=rt('id="t-read"','id="t-adv"');aw,adw=rt('id="t-adv"','id="t-calc"')
s=s.replace('RT_READ','%d min, plus %d in closed asides; Advanced tab %d min, plus %d'%(round(w/230),round(dw/230),round(aw/230),round(adw/230)))
open('../index.html','w').write(s)
print('reading words',w,round(w/230),'closed',dw,round(dw/230),'| advanced',aw,round(aw/230),'closed',adw,round(adw/230))
PY
if grep -q '@@' ../index.html; then echo "UNFILLED NUMBER"; grep -o '@@[^@]*@@' ../index.html | head; fi
if grep -q '{{' ../index.html; then echo "unexpanded link"; grep -o '{{[^}]*}}' ../index.html | head; fi
ED=$(printf '\342\200\224')  # the em-dash character, written as bytes so this file contains none
if grep -q "$ED" ../index.html; then echo "EM DASH FOUND"; grep -n -o ".\{30\}$ED.\{30\}" ../index.html | head; fi
wc -c ../index.html
# Reading time is measured from the rendered page by html_utils/audit_pages.mjs (230 words a minute, closed details apart)
# and written into 10_header.html by hand after each rebuild that changes the text (src/README.md, Length judgement).
