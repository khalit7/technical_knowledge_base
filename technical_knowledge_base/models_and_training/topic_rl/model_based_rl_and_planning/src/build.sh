#!/bin/sh
R=$(git -C "$(dirname "$0")" rev-parse --show-toplevel 2>/dev/null) && [ -x "$R/.venv/bin/python3" ] && PATH="$R/.venv/bin:$PATH"; export LC_ALL=en_US.UTF-8   # pin repo Python (3.12) and locale (glob order): page hashes depend on both
# Assemble ../index.html from parts/ (run with bash: bash src/build.sh).
# HTML: 01_head, 02_css (the Advanced tab's styles, scoped under #t-adv), 02_split (the split layout, skill template), 10_header (title and tab bar),
#   20_read_*.html (Reading tab: lesson 6), then 3x_tab_*.html in file-name order: 30_tab_adv_a/b/c (Advanced: the old Reading tab, A1 to A14), 39_tab_more (Further reading).
# JS: the course world (../../src/world/world.js, world_draw.js), then every *.js in parts/ in file-name order, each in its own <script>, 99_js_tabs.js last.
#   21_js_l6_0data.js is written by src/lesson_numbers.mjs; 22_js_l6_engine.js is the lesson's engine (also run by lesson_numbers.mjs);
#   20_js_mb_data.js is written by mk_data.py (the Advanced tab's engine 21_js_mb_engine.js; 25_js_s3.js, the 3D renderer, before the scenes 40 to 44).
# Links are written {{text|url}} (url may be n:<notion id>, or #t-<tab> for a link to a tab).
cd "$(dirname "$0")"
python3 -B dyna_room.py > dyna_room.out   # the lesson's code block and its real output (section 2)
{ cat parts/01_head.html parts/02_css.html parts/02_split.html parts/10_header.html $(LC_ALL=C ls parts/20_read_*.html)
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
# the code block (src/dyna_room.py, shown whole) and its output; print a static word count as a cross-check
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
s=s.replace('DYNA_CODE',html.escape(open('dyna_room.py').read().rstrip('\n'),quote=False))
s=s.replace('DYNA_OUT',html.escape(open('dyna_room.out').read().rstrip('\n'),quote=False))
open('../index.html','w').write(s)
print('reading static words: core',w,'closed',wt-w,'(about',round(w/230),'min core)')
PY
if grep -q '{{' ../index.html; then echo "unexpanded link"; grep -o '{{[^}]*}}' ../index.html | head; fi
D=$(printf '\342\200\224'); if grep -q "$D" ../index.html; then echo "EM DASH FOUND"; grep -n -o ".\{30\}$D.\{30\}" ../index.html | head; fi
wc -c ../index.html
