#!/bin/bash
R=$(git -C "$(dirname "$0")" rev-parse --show-toplevel 2>/dev/null) && [ -x "$R/.venv/bin/python3" ] && PATH="$R/.venv/bin:$PATH"; export LC_ALL=en_US.UTF-8   # pin repo Python (3.12) and locale (glob order): page hashes depend on both
# Assemble ../index.html from parts/ (run with bash: bash src/build.sh). Lesson 9 of the inference and serving course,
# Local inference: llama.cpp, GGUF and one machine (rebuilt in place 2026-12-21; the earlier page's Reading is now the Advanced tab).
# HTML: 01_head, 02_split (the split layout, skill template), 10_header (title and tab bar), 20_read_*.html (Reading tab: the lesson),
#   then 3x_tab_*.html in file-name order: 30_tab_adv_* (Advanced: the earlier page's sections A1 to A11, measured on an M1 Pro laptop),
#   31_tab_bytes (File explorer), 32_tab_fit (Fit and speed), 39_tab_more (Further reading).
# JS: the course world's figures (../../src/world/figdata.js, world_draw.js) before the page's own scripts, then every *.js in parts/
#   in file-name order, each in its own <script>, 99_js_tabs.js last.
# Data: src/code/l9_numbers.py reads this page's runs (src/runs/, made by code/l9_runs.py and code/l9_bytes.py), src/inputs/ and the
#   world's published.json, and writes parts/22_js_l9_data.js (window.L9) and out/l9.json, whose "fill" map replaces every @@key@@ in
#   the Reading tab. The Advanced tab's numbers come from window.LO and window.MF (gen_data.py, formats/gen_data.py), baked into the
#   static HTML by bake_facts.py.
# Links are written {{text|url}} (url may be n:<notion id>, or #t-<tab> for a link to a tab).
cd "$(dirname "$0")"
python3 -B code/l9_numbers.py > /dev/null || { echo "code/l9_numbers.py failed"; exit 1; }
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
python3 -I bake_facts.py ../index.html || { echo "BAKE FAILED"; exit 1; }
# Fill the numbers (@@key@@ from out/l9.json) and the reading time (stated by hand from html_utils/audit_pages.mjs, in reading_time.txt);
# print a static word count as a cross-check
python3 - <<'PY' || exit 1
import json, re, sys
s=open('../index.html').read()
fill=json.load(open('out/l9.json'))['fill']
used=set()
for _ in range(3):                       # a filled value may itself hold @@keys@@
    keys=set(re.findall(r'@@(\w+)@@',s)); used|=keys
    missing=sorted(keys-set(fill))
    if missing: print('UNKNOWN NUMBER KEYS', missing); sys.exit(1)
    s=re.sub(r'@@(\w+)@@',lambda m: fill[m.group(1)],s)
if re.search(r'@@\w+@@',s): print('UNFILLED @@ LEFT'); sys.exit(1)
a=s.index('id="t-read"');b=s.index('id="t-adv"')
t=re.sub(r'<script.*?</script>|<style.*?</style>','',s[a:b],flags=re.S)
d=re.sub(r'<details.*?</details>','',t,flags=re.S)
w=len(re.sub(r'<[^>]+>',' ',d).split());wt=len(re.sub(r'<[^>]+>',' ',t).split())
s=s.replace('READING_TIME',open('reading_time.txt').read().strip())
open('../index.html','w').write(s)
print('reading static words: core',w,'closed',wt-w,'(about',round(w/230),'min core); number keys used',len(used),'of',len(fill))
PY
if grep -q '{{' ../index.html; then echo "unexpanded link"; grep -o '{{[^}]*}}' ../index.html | head; fi
D=$(printf '\342\200\224'); if grep -q "$D" ../index.html; then echo "EM DASH FOUND"; grep -n -o ".\{30\}$D.\{30\}" ../index.html | head; fi
wc -c ../index.html
