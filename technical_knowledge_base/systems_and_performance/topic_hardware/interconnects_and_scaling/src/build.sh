#!/bin/bash
R=$(git -C "$(dirname "$0")" rev-parse --show-toplevel 2>/dev/null) && [ -x "$R/.venv/bin/python3" ] && PATH="$R/.venv/bin:$PATH"; export LC_ALL=en_US.UTF-8   # pin repo Python (3.12) and locale (glob order): page hashes depend on both
# Assemble ../index.html from parts/ (run with bash: bash src/build.sh). Lesson 9 of the hardware course, Networks for clusters (rebuilt 2026-12-18).
# HTML: 01_head, 02_split (the split layout, skill template), 10_header (title and tab bar), 20_read_*.html (Reading tab: the lesson),
#   then 3x_tab_*.html in file-name order: 30_tab_adv_a (Advanced: A1 to A8), 31_tab_sim (Collective simulator), 39_tab_more (Further reading).
# JS: the course world's figures (../../src/world/figdata.js, world_draw.js) before the page's own scripts, then every *.js in parts/
#   in file-name order, each in its own <script>, 99_js_tabs.js last.
# Data: parts/22_js_ic_data.js (window.IC) and out/expected.json are written by recompute.py (stdlib; reads the world's numbers.json and published.json).
# Links are written {{text|url}} (url may be n:<notion id>, or #t-<tab> for a link to a tab).
cd "$(dirname "$0")"
python3 -B recompute.py > /dev/null || { echo "recompute.py failed"; exit 1; }
{ cat parts/01_head.html parts/02_split.html parts/10_header.html $(LC_ALL=C ls parts/20_read_*.html)
  for f in $(LC_ALL=C ls parts/3*_tab_*.html); do cat "$f"; done
  echo '<div id="jsErr" hidden style="margin:12px 0;padding:10px 12px;border:1px solid #c2703a;border-radius:8px;font:13px/1.5 ui-monospace,Menlo,monospace;white-space:pre-wrap"></div>'
  cat parts/05z_errbox.js.html
  WD=../../src/world   # the hardware course's shared world (figure data and drawings)
  for f in $WD/figdata.js $WD/world_draw.js; do echo "<script>/* world: $(basename $f) */"; cat "$f"; echo '</script>'; done
  for f in $(LC_ALL=C ls parts/*.js); do [ "$(basename $f)" = 99_js_tabs.js ] && continue; echo "<script>/* $(basename $f) */"; cat "$f"; echo '</script>'; done
  echo "<script>/* 99_js_tabs.js */"; cat parts/99_js_tabs.js; echo '</script>'
  echo '</div></body></html>'; } | perl -CSD -pe '
s/\{\{([^|{}]+)\|([^{}]+)\}\}/my($t,$u)=($1,$2);if($u=~m{^#(t-[\w-]+)$}){"<a href=\"#\" data-tab=\"$1\">$t<\/a>"}else{$u=~s{^n:}{https:\/\/app.notion.com\/p\/};"<a href=\"$u\" target=\"_blank\" rel=\"noopener noreferrer\">$t<\/a>"}/ge;
' > ../index.html
# Fill in the reading times (stated by hand from html_utils/audit_pages.mjs, in reading_time.txt: line 1 the header, line 2 the Advanced card); print static word counts as a cross-check
python3 - <<'PY'
import re
s=open('../index.html').read()
def words(a,b):
    t=re.sub(r'<script.*?</script>|<style.*?</style>','',s[s.index(a):s.index(b)],flags=re.S)
    d=re.sub(r'<details.*?</details>','',t,flags=re.S)
    w=len(re.sub(r'<[^>]+>',' ',d).split());return w,len(re.sub(r'<[^>]+>',' ',t).split())-w
rt=open('reading_time.txt').read().strip().split('\n')
for n,(a,b) in (('reading',('id="t-read"','id="t-adv"')),('advanced',('id="t-adv"','id="t-sim"'))):
    w,c=words(a,b);print(n,'static words: core',w,'closed',c,'(about',round(w/230),'min core)')
s=s.replace('READING_TIME',rt[0]).replace('READING_ADV',rt[1] if len(rt)>1 else '')
open('../index.html','w').write(s)
PY
if grep -q '{{' ../index.html; then echo "unexpanded link"; grep -o '{{[^}]*}}' ../index.html | head; fi
D=$(printf '\342\200\224'); if grep -q "$D" ../index.html; then echo "EM DASH FOUND"; grep -n -o ".\{30\}$D.\{30\}" ../index.html | head; fi
wc -c ../index.html
