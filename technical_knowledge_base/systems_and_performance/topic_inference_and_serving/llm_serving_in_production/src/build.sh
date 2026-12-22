#!/bin/bash
R=$(git -C "$(dirname "$0")" rev-parse --show-toplevel 2>/dev/null) && [ -x "$R/.venv/bin/python3" ] && PATH="$R/.venv/bin:$PATH"; export LC_ALL=en_US.UTF-8   # pin repo Python (3.12) and locale (glob order): page hashes depend on both
# Assemble ../index.html from parts/ (bash src/build.sh). Lesson 12 of the inference and serving course, Serving in production: a fleet of
# replicas (rebuilt in place 2026-12-22; the October 2026 page is the Advanced tab, parts/30_tab_adv_*).
# Numbers: code/fl_numbers.py reads runs/fl_*.json (code/fl_run.py) and writes out/l12.json (every @@key@@) and parts/22_js_l12_data.js.
# A missing number stops the build. FL_DRAFT=<file> builds a draft there instead, with the missing numbers marked, and leaves ../index.html alone.
cd "$(dirname "$0")"
OUT=${FL_DRAFT:-../index.html}; export OUT
python3 -B code/fl_numbers.py || { echo "code/fl_numbers.py failed"; exit 1; }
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
' > $OUT
# Fill the numbers (@@key@@ from out/l12.json) and the reading time (stated by hand from html_utils/audit_pages.mjs, in reading_time.txt);
# print a static word count as a cross-check
python3 - <<'PY' || exit 1
import json, os, re, sys
s=open(os.environ['OUT']).read()
fill=json.load(open('out/l12.json'))['fill']
used=set()
for _ in range(3):                       # a filled value may itself hold @@keys@@
    keys=set(re.findall(r'@@(\w+)@@',s))-{'CAPP'}; used|=keys
    missing=sorted(keys-set(fill))
    if missing:
        print('UNKNOWN NUMBER KEYS', missing)
        if not os.environ.get('FL_DRAFT'): sys.exit(1)
        fill|={k:'<b style="color:var(--bad)">TODO: '+k.replace('_',' ')+'</b>' for k in missing}
    s=re.sub(r'@@(?!CAPP)(\w+)@@',lambda m: fill[m.group(1)],s)
a=s.index('id="t-read"');b=s.index('id="t-adv"')
t=re.sub(r'<script.*?</script>|<style.*?</style>','',s[a:b],flags=re.S)
d=re.sub(r'<details.*?</details>','',t,flags=re.S)
w=len(re.sub(r'<[^>]+>',' ',d).split());wt=len(re.sub(r'<[^>]+>',' ',t).split())
s=s.replace('READING_TIME',open('reading_time.txt').read().strip())
open(os.environ['OUT'],'w').write(s)
print('reading static words: core',w,'closed',wt-w,'(about',round(w/230),'min core); number keys used',len(used),'of',len(fill),'unused',sorted(set(fill)-used)[:12])
PY
if grep -q '{{' $OUT; then echo "unexpanded link"; grep -o '{{[^}]*}}' $OUT | head; fi
D=$(printf '\342\200\224'); if grep -q "$D" $OUT; then echo "EM DASH FOUND"; grep -n -o ".\{30\}$D.\{30\}" $OUT | head; fi
wc -c $OUT
