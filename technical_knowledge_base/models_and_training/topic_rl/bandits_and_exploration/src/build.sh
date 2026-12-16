#!/bin/sh
R=$(git -C "$(dirname "$0")" rev-parse --show-toplevel 2>/dev/null) && [ -x "$R/.venv/bin/python3" ] && PATH="$R/.venv/bin:$PATH"; export LC_ALL=en_US.UTF-8   # pin repo Python (3.12) and locale (glob order): page hashes depend on both
# Assemble ../index.html from parts/ (run with bash: bash src/build.sh).
# HTML: 01_head, 02_split (the split layout, skill template), 02_css, 10_header (title and tab bar), 20_read_*.html (Reading tab: lesson 1),
#   then 3x_tab_*.html in file-name order: 30_tab_adv_* (Advanced: the old Reading tab), 31_tab_test (10-armed testbed), 39_tab_more (Further reading).
# JS: the course world (../../src/world/world.js, world_draw.js), then every *.js in parts/ in file-name order, each in its own <script>, 99_js_tabs.js last.
# parts/26_js_bl_0data.js is written by src/lesson_numbers.mjs; parts/22_js_bx_0data.js by src/make_data.mjs (the Advanced tab's engine).
# Links are written {{text|url}} (url may be n:<notion id>, or #t-<tab> for a link to a tab).
cd "$(dirname "$0")"
python3 -B doors.py > doors_out.txt   # the lesson's code block and its real output (section 6)
{ cat parts/01_head.html parts/02_split.html parts/02_css.html parts/10_header.html $(LC_ALL=C ls parts/20_read_*.html)
  for f in $(LC_ALL=C ls parts/3*_tab_*.html); do cat "$f"; done
  echo '<div id="jsErr" hidden style="margin:12px 0;padding:10px 12px;border:1px solid #c2703a;border-radius:8px;font:13px/1.5 ui-monospace,Menlo,monospace;white-space:pre-wrap"></div>'
  cat parts/05z_errbox.js.html
  WD=../../src/world   # the RL course's shared world (engine and drawings), before the page's own scripts
  for f in $WD/world.js $WD/world_draw.js; do echo "<script>/* world: $(basename $f) */"; cat "$f"; echo '</script>'; done
  for f in $(LC_ALL=C ls parts/*.js); do [ "$(basename $f)" = 99_js_tabs.js ] && continue; echo "<script>/* $(basename $f) */"; cat "$f"; echo '</script>'; done
  echo "<script>/* 99_js_tabs.js */"; cat parts/99_js_tabs.js; echo '</script>'
  echo '</div></body></html>'; } | perl -CSD -pe '
s/\{\{([^|{}]+)\|([^{}]+)\}\}/my($t,$u)=($1,$2);if($u=~m{^#(t-[\w-]+)$}){"<a href=\"#\" data-tab=\"$1\">$t<\/a>"}else{$u=~s{^n:}{https:\/\/app.notion.com\/p\/};"<a href=\"$u\" target=\"_blank\" rel=\"noopener noreferrer\">$t<\/a>"}/ge;
' > ../index.html
# Fill in: the reading time (stated by hand from html_utils/audit_pages.mjs, in reading_time.txt), the best-resources total,
# the code block (src/doors.py, shown whole) and its output; print a static word count as a cross-check
python3 - <<'PY'
import re, html
s=open('../index.html').read()
a=s.index('id="t-read"');b=s.index('id="t-adv"')
t=re.sub(r'<script.*?</script>|<style.*?</style>','',s[a:b],flags=re.S)
d=re.sub(r'<details.*?</details>','',t,flags=re.S)
w=len(re.sub(r'<[^>]+>',' ',d).split());wt=len(re.sub(r'<[^>]+>',' ',t).split())
tot=0
for x in re.findall(r'class="rt">\(([^)]*)\)',s[s.index('id="more-best"'):s.index('id="more-end-best"')]):
    h=re.search(r'(\d+)h',x);mm=re.search(r'(\d+) ?m(?:in)?\b',x)
    tot+=(int(h.group(1))*60 if h else 0)+(int(mm.group(1)) if mm else 0)
s=s.replace('RES_TIME','%dh %02dm'%(tot//60,tot%60))
s=s.replace('READING_TIME',open('reading_time.txt').read().strip())
s=s.replace('DOORS_CODE',html.escape(open('doors.py').read().rstrip('\n'),quote=False))
s=s.replace('DOORS_OUT',html.escape(open('doors_out.txt').read().rstrip('\n'),quote=False))
open('../index.html','w').write(s)
print('reading static words: core',w,'closed',wt-w,'(about',round(w/230),'min core)')
PY
if grep -q '{{' ../index.html; then echo "unexpanded link"; grep -o '{{[^}]*}}' ../index.html | head; fi
D=$(printf '\342\200\224'); if grep -q "$D" ../index.html; then echo "EM DASH FOUND"; grep -n -o ".\{30\}$D.\{30\}" ../index.html | head; fi
wc -c ../index.html
