#!/bin/bash
R=$(git -C "$(dirname "$0")" rev-parse --show-toplevel 2>/dev/null) && [ -x "$R/.venv/bin/python3" ] && PATH="$R/.venv/bin:$PATH"; export LC_ALL=en_US.UTF-8   # pin repo Python (3.12) and locale (glob order): page hashes depend on both
# Assemble ../index.html from parts/. Run with bash.
# HTML: 01_head, 02_css, 02_split (the split layout, skill template), 10_header, the Reading tab (20_read_*.html: lesson 8 of the RL course), then the
# other tabs in byte order (31_tab_adv_*: Advanced, the page's former Reading tab; 35_tab_roll: Real rollouts; 39_tab_more: Further reading).
# JS: the course's world (../../src/world: world.js, world_draw.js), then every *.js in parts/ in byte order, each in its own <script>, 99_js_tabs.js last.
# The lesson's data part (parts/40_js_l8_0data.js) is written by make_l8_data.py from l8_numbers.json (l8_numbers.py); grpo_step.out (grpo_step.py) is pasted into section 4;
# rlhf_walk.json (rlhf_walk.py, needs torch) feeds the same data part, and the marked lines of rlhf_walk.py are pasted into section 3; grpo_walk.json and grpo_walk.py (needs torch) do the same for section 4.
# Links are written {{text|url}} (url may be n:<notion id>, #t-<tab> for a link to a tab, or #t-<tab>/<element id> for a section in it).
cd "$(dirname "$0")"
{ cat parts/01_head.html parts/02_css.html parts/02_split.html parts/10_header.html $(LC_ALL=C ls parts/20_read_*.html)
  for f in $(LC_ALL=C ls parts/3*_tab_*.html); do cat "$f"; done
  echo '<div id="jsErr" hidden style="margin:12px 0;padding:10px 12px;border:1px solid #c2703a;border-radius:8px;font:13px/1.5 ui-monospace,Menlo,monospace;white-space:pre-wrap"></div>'
  echo '</div>'
  cat parts/05z_errbox.js.html
  WD=../../src/world   # the RL course's shared world (engine and drawings), before the page's own scripts
  for f in $WD/world.js $WD/world_draw.js; do echo "<script>/* world: $(basename $f) */"; cat "$f"; echo '</script>'; done
  for f in $(LC_ALL=C ls parts/*.js); do [ "$(basename $f)" = 99_js_tabs.js ] && continue; echo "<script>/* $(basename $f) */"; cat "$f"; echo '</script>'; done
  echo "<script>/* 99_js_tabs.js */"; cat parts/99_js_tabs.js; echo '</script>'
  echo '</body></html>'; } | perl -CSD -pe '
s/\{\{([^|{}]+)\|([^{}]+)\}\}/my($t,$u)=($1,$2);if($u=~m{^#(t-[\w-]+)(?:\/([\w-]+))?$}){"<a href=\"#\" data-tab=\"$1\"".(defined $2?" data-to=\"$2\"":"").">$t<\/a>"}else{$u=~s{^n:}{https:\/\/app.notion.com\/p\/};"<a href=\"$u\" target=\"_blank\" rel=\"noopener noreferrer\">$t<\/a>"}/ge;
' > ../index.html
python3 - <<'PY'
import html
s=open('../index.html').read()
s=s.replace('GRPO_STEP_OUT',html.escape(open('grpo_step.out').read().rstrip('\n'),quote=False))
for mark,src in (('RLHF_CODE','rlhf_walk.py'),('GRPO_CODE','grpo_walk.py')):   # sections 3 and 4: each code block is the code its script runs, between the two marks
    c=open(src).read()
    c=c.split("# ---- the page's code\n")[1].split("# ---- end of the page's code")[0].rstrip('\n')
    c='\n'.join(l for l in c.split('\n') if 'track.append' not in l)
    s=s.replace(mark,html.escape(c,quote=False))
open('../index.html','w').write(s)
PY
if grep -q '{{' ../index.html; then echo "unexpanded link"; grep -o '{{[^}]*}}' ../index.html | head; fi
ED=$(printf '\342\200\224')  # the em-dash character, written as bytes so this file contains none
if grep -q "$ED" ../index.html; then echo "EM DASH FOUND"; grep -n -o ".\{30\}$ED.\{30\}" ../index.html | head; fi
# reading time (230 words per minute over the Reading tab's visible text) and the resources total (Best resources and Papers)
python3 - <<'PY'
import re
s=open('../index.html').read()
a=s.index('id="t-read"');b=s.index('id="t-adv"')
t=re.sub(r'<script.*?</script>|<style.*?</style>','',s[a:b],flags=re.S);t=re.sub(r'<[^>]+>',' ',t)
w=len(t.split());m=round(w/230)
fr=s[s.index('id="more-lesson"'):s.index('id="more-here"')]+s[s.index('id="more-best"'):]   # outside resources: For this lesson, and Best resources onward
tot=0
for x in re.findall(r'class="rt">\(([^)]*)\)',fr):
    h=re.search(r'(\d+)h',x);mm=re.search(r'(\d+) ?m(?:in)?\b',x)
    tot+=(int(h.group(1))*60 if h else 0)+(int(mm.group(1)) if mm else 0)
res='%dh %02dm'%(tot//60,tot%60)
s=s.replace('RT_MIN',str(m)).replace('RES_TIME',res)
open('../index.html','w').write(s)
print('reading words',w,'minutes',m,'resources',res)
PY
wc -c ../index.html
