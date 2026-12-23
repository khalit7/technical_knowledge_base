#!/bin/sh
R=$(git -C "$(dirname "$0")" rev-parse --show-toplevel 2>/dev/null) && [ -x "$R/.venv/bin/python3" ] && PATH="$R/.venv/bin:$PATH"; export LC_ALL=en_US.UTF-8   # pin repo Python (3.12) and locale (glob order): page hashes depend on both
# Assemble ../index.html from parts/. Run with bash.
# HTML: 01_head, 02_split (the split layout, skill template), 10_header (title and tab bar), 20_read_*.html (the lesson, Reading tab),
# then 3x_tab_*.html (31_tab_adv_*: the Advanced tab, the page's former Reading tab; 39_tab_more: Further reading), in byte order.
# JS: the course's world (../../src/world: world.js, world_draw.js), then every *.js in parts/ in byte order, each in its own <script>, 99_js_tabs.js last.
# Links may be written {{text|url}}: url may be n:<notion id>, #t-<tab> for another tab, or #t-<tab>/<element id> for a section in it.
# The lesson's data part (parts/40_js_l5_0data.js) is written by src/make_data.py from src/fog_pg.json (src/fog_pg.py);
# section 7's worked PPO iteration and its code come from src/ppo_walk.py (ppo_walk.json);
# the PyTorch output shown in section 3 is src/reinforce_torch.out (src/reinforce_torch.py, run with a Python that has torch).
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
s/\{\{([^|{}]+)\|([^{}]+)\}\}/my($t,$u)=($1,$2);if($u=~m{^#(t-[\w-]+)(?:\/([\w-]+))?$}){"<a href=\"#\" data-tab=\"$1\"".(defined $2?" data-to=\"$2\"":"").">$t<\/a>"}else{$u=~s{^n:}{https:\/\/app.notion.com\/p\/};"<a href=\"$u\" target=\"_blank\" rel=\"noopener noreferrer\">$t<\/a>"}/ge;
' > ../index.html
python3 - <<'PY'
import html
s=open('../index.html').read()
s=s.replace('REINFORCE_OUT',html.escape(open('reinforce_torch.out').read().rstrip('\n'),quote=False))
# the PPO code shown in section 7 is the code ppo_walk.py runs
c=open('ppo_walk.py').read().split("# ---- the page's code",1)[1].split('\n',1)[1].split('# ---- end of the page',1)[0].strip('\n').split('\n\n')
play='\n\n'.join(c[1:-2])
for k,v in (('PPO_CODE_0',c[0]),('PPO_CODE_1',play),('PPO_CODE_2',c[-2]),('PPO_CODE_3',c[-1].replace('; track.append(ratio.tolist()); opt.step()','; opt.step()'))): s=s.replace(k,html.escape(v,quote=False))
open('../index.html','w').write(s)
PY
if grep -q '{{' ../index.html; then echo "unexpanded link"; grep -o '{{[^}]*}}' ../index.html | head; fi
ED=$(printf '\342\200\224')  # the em-dash character, written as bytes so this file contains none
if grep -q "$ED" ../index.html; then echo "EM DASH FOUND"; grep -n -o ".\{30\}$ED.\{30\}" ../index.html | head; fi
wc -c ../index.html
