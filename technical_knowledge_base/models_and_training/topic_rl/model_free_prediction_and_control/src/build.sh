#!/bin/sh
R=$(git -C "$(dirname "$0")" rev-parse --show-toplevel 2>/dev/null) && [ -x "$R/.venv/bin/python3" ] && PATH="$R/.venv/bin:$PATH"; export LC_ALL=en_US.UTF-8   # pin repo Python (3.12) and locale (glob order): page hashes depend on both
# Assemble ../index.html from parts/. Run with bash: bash src/build.sh
# HTML: 01_head, 02_split (the skill's split-layout CSS, unchanged), 10_header (title and tab bar), 20_read_*.html (the lesson, Reading tab),
# then 3x_tab_*.html (Advanced, Further reading), all in byte order.
# JS: the RL course's shared world (../../src/world: engine RLW and drawings RLWD) first, then every *.js in parts/ in byte order, each in its own <script>, 99_js_tabs.js last.
# Links may be written {{text|url}}: url may be n:<notion id>, #t-<tab> for another tab, or #t-<tab>/<element id> for a section in it; plain <a> tags pass through.
cd "$(dirname "$0")"
{ cat parts/01_head.html parts/02_split.html parts/10_header.html $(LC_ALL=C ls parts/20_read_*.html)
  for f in $(LC_ALL=C ls parts/3*_tab_*.html); do cat "$f"; done
  echo '<div id="jsErr" hidden style="margin:12px 0;padding:10px 12px;border:1px solid #c2703a;border-radius:8px;font:13px/1.5 ui-monospace,Menlo,monospace;white-space:pre-wrap"></div>'
  cat parts/05z_errbox.js.html
  WD=../../src/world   # the RL course's shared world (engine and drawings), before the page's own scripts
  for f in $WD/world.js $WD/world_draw.js; do echo "<script>/* world: $(basename $f) */"; cat "$f"; echo '</script>'; done
  for f in $(LC_ALL=C ls parts/*.js); do [ "$(basename $f)" = 99_js_tabs.js ] && continue; echo "<script>/* $(basename $f) */"; cat "$f"; echo '</script>'; done
  echo "<script>/* 99_js_tabs.js */"; cat parts/99_js_tabs.js; echo '</script>'
  echo '</div></body></html>'; } | perl -CSD -pe '
s/\{\{([^|{}]+)\|([^{}]+)\}\}/my($t,$u)=($1,$2);if($u=~m{^#(t-[\w-]+)(?:\/([\w-]+))?$}){"<a href=\"#\" data-tab=\"$1\"".(defined $2?" data-sec=\"$2\"":"").">$t<\/a>"}else{$u=~s{^n:}{https:\/\/app.notion.com\/p\/};"<a href=\"$u\" target=\"_blank\" rel=\"noopener noreferrer\">$t<\/a>"}/ge;
' > ../index.html
if grep -q '{{' ../index.html; then echo "unexpanded link"; grep -o '{{[^}]*}}' ../index.html | head; fi
ED=$(printf '\342\200\224')  # the em-dash character, written as bytes so this file contains none
if grep -q "$ED" ../index.html; then echo "EM DASH FOUND"; grep -n -o ".\{30\}$ED.\{30\}" ../index.html | head; fi
# The lesson's two Python scripts are shown whole in closed "Show the code" blocks (placeholders MF_PRED_CODE, MF_CTRL_CODE),
# with their real output (MF_PRED_OUT, MF_CTRL_OUT, written by running them: see src/README.md); the best-resources total fills RES_TIME
python3 - <<'PY'
import re, html
s=open('../index.html').read()
def code(f):
    c=open(f).read(); c=c[c.index('import '):].rstrip('\n'); return html.escape(c,quote=False)
def out(f):
    return html.escape(open(f).read().rstrip('\n'),quote=False)
s=s.replace('MF_PRED_CODE',code('mc_td_room.py')).replace('MF_CTRL_CODE',code('sarsa_q_cliff.py'))
s=s.replace('MF_PRED_OUT',out('mc_td_room.out')).replace('MF_CTRL_OUT',out('sarsa_q_cliff.out'))
tot=0
a=s.find('id="more-best"');b=s.find('id="more-end-best"')
if a>0 and b>a:
    for x in re.findall(r'class="rt">\(([^)]*)\)',s[a:b]):
        h=re.search(r'(\d+)h',x);mm=re.search(r'(\d+) ?m(?:in)?\b',x)
        tot+=(int(h.group(1))*60 if h else 0)+(int(mm.group(1)) if mm else 0)
s=s.replace('RES_TIME','%dh %02dm'%(tot//60,tot%60))
open('../index.html','w').write(s)
r=s[s.index('id="t-read"'):s.index('id="t-adv"')]
t=re.sub(r'<script.*?</script>|<style.*?</style>','',r,flags=re.S);d=re.sub(r'<details.*?</details>','',t,flags=re.S)
w=len(re.sub(r'<[^>]+>',' ',d).split());wt=len(re.sub(r'<[^>]+>',' ',t).split())
print('reading static words: core',w,'closed',wt-w,'(about',round(w/230),'min core)')
PY
wc -c ../index.html
