#!/bin/bash
R=$(git -C "$(dirname "$0")" rev-parse --show-toplevel 2>/dev/null) && [ -x "$R/.venv/bin/python3" ] && PATH="$R/.venv/bin:$PATH"; export LC_ALL=en_US.UTF-8   # pin repo Python (3.12) and locale (glob order): page hashes depend on both
# Assemble ../index.html from parts/ (run with bash: bash src/build.sh). Lesson 10 of the inference and serving course,
# Speculative decoding: several tokens per read (rebuilt in place 2026-12-22; the earlier page's Reading is now the Advanced tab).
# HTML: 01_head, 02_split (the split layout, skill template), 10_header (title and tab bar), 20_read_*.html (Reading tab: the lesson),
#   then 3x_tab_*.html in file-name order: 30_tab_adv_* (Advanced: the earlier page's sections, A0 to A8), 33_tab_dr (Drafters measured),
#   39_tab_more (Further reading).
# JS: the course world's figures (../../src/world/figdata.js, world_draw.js) before the page's own scripts, then every *.js in parts/
#   in file-name order, each in its own <script>, 99_js_tabs.js last. Order that matters: 15 data, 21 RD, 22 SD helpers, 23 cost
#   (SD.h100t, SD.m1t), 25_js_s3 (renderer), then the scenes 40 to 43.
# Data: code/sd_numbers.py reads this page's runs (runs/sd_*.json, made by code/sd_loop.py and code/sd_vllm.py) and the world's
#   numbers.json, and writes parts/22_js_l10_data.js (window.L10) and out/l10.json, whose "fill" map replaces every @@key@@ in the
#   Reading tab. The Advanced tab's numbers come from data.json (build_data.py, results/), baked in by fill_static.py.
# Links are written {{text|url}} (url may be n:<notion id>, or #t-<tab> for a link to a tab).
cd "$(dirname "$0")"
python3 -B code/sd_numbers.py > /dev/null || { echo "code/sd_numbers.py failed"; exit 1; }
{ cat parts/01_head.html parts/02_split.html parts/10_header.html $(LC_ALL=C ls parts/20_read_*.html)
  for f in $(LC_ALL=C ls parts/3*_tab_*.html); do cat "$f"; done
  echo '<div id="jsErr" hidden style="margin:12px 0;padding:10px 12px;border:1px solid #c2703a;border-radius:8px;font:13px/1.5 ui-monospace,Menlo,monospace;white-space:pre-wrap"></div>'
  cat parts/05z_errbox.js.html
  WD=../../src/world   # the inference course's shared world (figure data and drawings)
  for f in $WD/figdata.js $WD/world_draw.js; do echo "<script>/* world: $(basename $f) */"; cat "$f"; echo '</script>'; done
  for f in $(LC_ALL=C ls parts/*.js); do [ "$(basename $f)" = 99_js_tabs.js ] && continue; echo "<script>/* $(basename $f) */"; cat "$f"; echo '</script>'; done
  echo "<script>/* 99_js_tabs.js */"; cat parts/99_js_tabs.js; echo '</script>'
  echo '</div></body></html>'; } | perl -CSD -pe '
s/\{\{([^|{}]+)\|([^{}]+)\}\}/my($t,$u)=($1,$2);if($u=~m{^#(t-[\w-]+)$}){"<a href=\"#\" data-tab=\"$1\">$t<\/a>"}else{$u=~s{^n:}{https:\/\/app.notion.com\/p\/};"<a href=\"$u\" target=\"_blank\" rel=\"noopener noreferrer\">$t<\/a>"}/ge;
' > ../index.html
python3 -I fill_static.py ../index.html || exit 1
# Fill the numbers (@@key@@ from out/l10.json) and the reading time (stated by hand from html_utils/audit_pages.mjs, in reading_time.txt);
# print a static word count as a cross-check
python3 - <<'PY' || exit 1
import json, re, sys
s=open('../index.html').read()
fill=json.load(open('out/l10.json'))['fill']
used=set()
for _ in range(3):                       # a filled value may itself hold @@keys@@
    keys=set(re.findall(r'@@(\w+)@@',s))-{'CAPP'}; used|=keys
    missing=sorted(keys-set(fill))
    if missing:
        import os
        print('UNKNOWN NUMBER KEYS', missing)
        if not os.environ.get('SD_DEV'): sys.exit(1)      # SD_DEV=1: drafts only, marks them
        fill|={k:'<b style="color:var(--bad)">TODO: '+k.replace('_',' ')+'</b>' for k in missing}
    s=re.sub(r'@@(?!CAPP)(\w+)@@',lambda m: fill[m.group(1)],s)
a=s.index('id="t-read"');b=s.index('id="t-adv"')
t=re.sub(r'<script.*?</script>|<style.*?</style>','',s[a:b],flags=re.S)
d=re.sub(r'<details.*?</details>','',t,flags=re.S)
w=len(re.sub(r'<[^>]+>',' ',d).split());wt=len(re.sub(r'<[^>]+>',' ',t).split())
s=s.replace('READING_TIME',open('reading_time.txt').read().strip())
open('../index.html','w').write(s)
print('reading static words: core',w,'closed',wt-w,'(about',round(w/230),'min core); number keys used',len(used),'of',len(fill),'unused',sorted(set(fill)-used)[:12])
PY
if grep -q '{{' ../index.html; then echo "unexpanded link"; grep -o '{{[^}]*}}' ../index.html | head; fi
D=$(printf '\342\200\224'); if grep -q "$D" ../index.html; then echo "EM DASH FOUND"; grep -n -o ".\{30\}$D.\{30\}" ../index.html | head; fi
wc -c ../index.html
