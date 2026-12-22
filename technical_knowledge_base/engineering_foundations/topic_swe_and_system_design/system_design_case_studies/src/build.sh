#!/bin/bash
R=$(git -C "$(dirname "$0")" rev-parse --show-toplevel 2>/dev/null) && [ -x "$R/.venv/bin/python3" ] && PATH="$R/.venv/bin:$PATH"; export LC_ALL=en_US.UTF-8   # pin repo Python (3.12) and locale (glob order): page hashes depend on both
# Assemble ../index.html from parts/ (run with bash: bash src/build.sh). Lesson 14 of the SWE and system design course, System design case studies.
# HTML: 01_head, 02_split (the split layout, skill template), 02_old_css (styles of the older designs), 10_header, 20_read_*.html (Reading tab: the lesson),
#   then 3x_tab_*.html in file-name order: 30_tab_adv_a to k (Advanced), 31_tab_drill (Design drill), 39_tab_more (Further reading).
# JS: the course world's figures (../../src/world/figdata.js, world_draw.js) before the page's own scripts, then every *.js in parts/
#   in file-name order, each in its own <script>, 99_js_tabs.js last.
# Data: parts/22_js_l14_data.js (window.L14) and out/l14.json (with the prose tokens @NAME@) are written by src/lab/l14_data.py from this
#   page's runs (src/runs/l14_*.json, made by src/lab/l14_runs.py); src/lab/l14_numbers.py stops the build on a number without an origin.
#   parts/23_js_est_data.js (the older designs' estimates) is written by src/recompute.py.
# Links are written {{text|url}} (url may be n:<notion id>, or #t-<tab> for a link to a tab).
cd "$(dirname "$0")"
python3 -B lab/l14_data.py > /dev/null || { echo "lab/l14_data.py failed"; exit 1; }
python3 -B lab/l14_numbers.py || { echo "a number without a checked origin (see above): page not written"; exit 1; }
{ cat parts/01_head.html parts/02_split.html parts/02_old_css.html parts/10_header.html $(LC_ALL=C ls parts/20_read_*.html)
  for f in $(LC_ALL=C ls parts/3?_tab_*.html); do cat "$f"; done
  echo '<div id="jsErr" hidden style="margin:12px 0;padding:10px 12px;border:1px solid #c2703a;border-radius:8px;font:13px/1.5 ui-monospace,Menlo,monospace;white-space:pre-wrap"></div>'
  cat parts/05z_errbox.js.html
  WD=../../src/world   # the SWE course's shared world (figure data and drawings)
  for f in $WD/figdata.js $WD/world_draw.js; do echo "<script>/* world: $(basename $f) */"; cat "$f"; echo '</script>'; done
  for f in $(LC_ALL=C ls parts/*.js); do [ "$(basename $f)" = 99_js_tabs.js ] && continue; echo "<script>/* $(basename $f) */"; cat "$f"; echo '</script>'; done
  echo "<script>/* 99_js_tabs.js */"; cat parts/99_js_tabs.js; echo '</script>'
  echo '</div></body></html>'; } | perl -CSD -pe '
s/\{\{([^|{}]+)\|([^{}]+)\}\}/my($t,$u)=($1,$2);if($u=~m{^#(t-[\w-]+)$}){"<a href=\"#\" data-tab=\"$1\">$t<\/a>"}else{$u=~s{^n:}{https:\/\/app.notion.com\/p\/};"<a href=\"$u\" target=\"_blank\" rel=\"noopener noreferrer\">$t<\/a>"}/ge;
' > ../index.html
# Fill in the reading time (stated by hand from html_utils/audit_pages.mjs, in reading_time.txt); print a static word count as a cross-check
python3 - <<'PY'
import re
s=open('../index.html').read()
a=s.index('id="t-read"');b=s.index('id="t-adv"')
t=re.sub(r'<script.*?</script>|<style.*?</style>','',s[a:b],flags=re.S)
d=re.sub(r'<details.*?</details>','',t,flags=re.S)
w=len(re.sub(r'<[^>]+>',' ',d).split());wt=len(re.sub(r'<[^>]+>',' ',t).split())
s=s.replace('READING_TIME',open('reading_time.txt').read().strip())
import json as J
for k,v in J.load(open('out/l14.json'))['tokens'].items(): s=s.replace('@'+k+'@',v)
left=re.findall(r'@[A-Z][A-Z0-9_]*@',s)
if left: print('UNFILLED TOKENS',sorted(set(left)))
open('../index.html','w').write(s)
print('reading static words: core',w,'closed',wt-w,'(about',round(w/230),'min core)')
PY
if grep -q '{{' ../index.html; then echo "unexpanded link"; grep -o '{{[^}]*}}' ../index.html | head; fi
D=$(printf '\342\200\224'); if grep -q "$D" ../index.html; then echo "EM DASH FOUND"; grep -n -o ".\{30\}$D.\{30\}" ../index.html | head; fi
wc -c ../index.html
