#!/bin/sh
R=$(git -C "$(dirname "$0")" rev-parse --show-toplevel 2>/dev/null) && [ -x "$R/.venv/bin/python3" ] && PATH="$R/.venv/bin:$PATH"; export LC_ALL=en_US.UTF-8   # pin repo Python (3.12) and locale (glob order): page hashes depend on both
# Assemble ../index.html from parts/ (run with bash: bash src/build.sh).
# HTML: 01_head, 02_css, 02_split, 10_header, 20_read_*.html (Reading tab: the lesson), 3x_tab_*.html (Advanced, then Further reading).
# JS: the course's shared world (../../src/world: world.js, world_draw.js), then every *.js in parts/ in byte order, each in its
# own <script>, 99_js_tabs.js (the tab wiring) last.
# Links are written {{text|url}} (url may be n:<notion id>, or #t-<tab> for a link to a tab).
# The lesson's data part parts/26_js_l4_data.js and the text's run numbers (fills.json, @@KEY@@ in the parts) are written by
# make_data.py from big_room_out.json and lesson_numbers.json.
cd "$(dirname "$0")"
python3 make_data.py || exit 1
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
# the code shown on the page is cut from big_room_dqn.py between its "--- page: <name> (start|end)" markers
python3 - <<'PY'
import html, re
s = open('../index.html').read(); code = open('big_room_dqn.py').read()
def cut(name):
    m = re.search(r'# --- page: ' + re.escape(name) + r' \(start\)\n(.*?)\n\s*# --- page: ' + re.escape(name) + r' \(end\)', code, re.S)
    lines = m.group(1).split('\n'); ind = min(len(l) - len(l.lstrip()) for l in lines if l.strip())
    return html.escape('\n'.join(l[ind:] for l in lines), quote=False)
# section 2 shows only the lines of the update its plain version runs (no replay, no target network), unchanged but
# for their end-of-line comments where those name a later section's fix
full = cut('one update').split('\n')
keep = ('idx = np.arange', 'xs, xn =', 'with torch.no_grad', 'qn = net(xn).max', 'y = torch.tensor', 'q = net(xs)', 'loss =', 'opt.zero_grad')
plain = []
for l in full:
    if any(k in l for k in keep):
        t = l.strip()
        if 'idx = np.arange' in t or 'qn = net(xn).max' in t:
            t = t.split('#')[0].rstrip()
        plain.append(('    ' if t.startswith(('qn =', 'y =')) else '') + t)
s = s.replace('CODE_PLAIN', '\n'.join(plain))
walk = open('dqn_walk.py').read().split("# ---- the page's code\n")[1].split("# ---- end of the page's code")[0]
s = s.replace('CODE_DQN', html.escape('\n'.join(l for l in walk.rstrip().split('\n') if not l.rstrip().endswith('#!')), quote=False))   # dqn_walk.py's loop, without its recording lines
for key, name in (('CODE_NET', 'the network'), ('CODE_UPDATE', 'one update')):
    s = s.replace(key, cut(name))
# the run numbers in the text (@@KEY@@) are written by make_data.py into fills.json, from the script's output
import json
for k, v in json.load(open('fills.json')).items():
    s = s.replace('@@' + k + '@@', v)
left = sorted(set(re.findall(r'@@[A-Z0-9_]+@@', s)))
if left: print('UNFILLED', left)
open('../index.html', 'w').write(s)
PY
if grep -q '{{' ../index.html; then echo "unexpanded link"; grep -o '{{[^}]*}}' ../index.html | head; fi
D=$(printf '\342\200\224'); if grep -q "$D" ../index.html; then echo "EM DASH FOUND"; grep -n -o ".\{30\}$D.\{30\}" ../index.html | head; fi
wc -c ../index.html
# Reading time: the header states it by hand from html_utils/audit_pages.mjs (230 words a minute, core and closed details apart)
