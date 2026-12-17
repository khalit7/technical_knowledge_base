#!/bin/bash
R=$(git -C "$(dirname "$0")" rev-parse --show-toplevel 2>/dev/null) && [ -x "$R/.venv/bin/python3" ] && PATH="$R/.venv/bin:$PATH"; export LC_ALL=en_US.UTF-8   # pin repo Python (3.12) and locale (glob order): page hashes depend on both
# Assemble ../index.html from parts/ (lesson 14 of the LLM training course: Distillation and small models).
# HTML order: 01_head, 02_split (the split layout, template), 10_header (title and tab bar), 20_read_*.html (Reading tab,
#   byte order: 20_read_a opens it, 20_read_z closes it), then 3*_tab_*.html (Advanced, the toy lab, Further reading).
# JS: the world's shared figures (../../src/world/world_draw.js) first, then every *.js in parts/ in file-name order, each in its
#   own <script>; 99_js_tabs.js (the tab wiring) last; 25_js_s3.js (the 3D renderer, template) loads before the 28_js_sc_*.js scenes.
# Data: parts/22_js_ds_0data.js (window.DSL14) is written by make_data.py from out/ (distil_runs.py, probe.py);
#   parts/20_js_data.js (window.DS, the old page's figures) by recompute.py from inputs/ (rerun only when inputs change).
# Links: {{text|url}} becomes an external link (new tab); url may be n:<notion id>, #t-<tab> (switches tab) or #s-<id> (a section).
cd "$(dirname "$0")" || exit 1
python3 -B make_data.py || exit 1
WD=../../src/world
P=parts
reads=$(ls $P/20_read_*.html 2>/dev/null | LC_ALL=C sort)
tabs=$(ls $P/3*_tab_*.html 2>/dev/null | LC_ALL=C sort)
js=$(ls $P/*.js 2>/dev/null | LC_ALL=C sort)
{ cat $P/01_head.html
  cat $P/02_split.html
  cat $P/10_header.html
  for f in $reads; do cat "$f"; done
  for f in $tabs; do cat "$f"; done
  echo '<div id="jsErr" hidden style="margin:12px 0;padding:10px 12px;border:1px solid #c2703a;border-radius:8px;font:13px/1.5 ui-monospace,Menlo,monospace;white-space:pre-wrap"></div>'
  cat $P/05z_errbox.js.html
  for f in $WD/world_draw.js; do echo "<script>/* world: $(basename $f) */"; cat "$f"; echo '</script>'; done
  for f in $js; do [ "$(basename "$f")" = 99_js_tabs.js ] && continue; echo "<script>/* $(basename "$f") */"; cat "$f"; echo '</script>'; done
  echo "<script>/* 99_js_tabs.js */"; cat $P/99_js_tabs.js; echo '</script>'
  echo '</div></body></html>'; } | perl -CSD -pe '
s/\{\{([^|{}]+)\|([^{}]+)\}\}/my($t,$u)=($1,$2);if($u=~m{^#(t-[\w-]+)$}){"<a href=\"#\" data-tab=\"$1\">$t<\/a>"}elsif($u=~m{^#([\w-]+)$}){"<a href=\"#$1\">$t<\/a>"}else{$u=~s{^n:}{https:\/\/app.notion.com\/p\/};"<a href=\"$u\" target=\"_blank\" rel=\"noopener noreferrer\">$t<\/a>"}/ge;
' > ../index.html
# the reading time, stated from html_utils/audit_pages.mjs (src/reading_time.txt)
python3 - <<'PY'
import json,re,sys
s=open('../index.html').read();s=s.replace('READING_TIME',open('reading_time.txt').read().strip())
P=json.load(open('out/prose.json'));bad=sorted(set(k for k in re.findall(r'\[\[([A-Za-z][\w.-]*)\]\]',s) if k not in P))
import os
if bad and os.environ.get('DRAFT'):print('DRAFT: unknown prose keys shown as ??: '+', '.join(bad));P.update({k:'??' for k in bad})
elif bad:sys.exit('unknown prose keys: '+', '.join(bad))
s=re.sub(r'\[\[([A-Za-z][\w.-]*)\]\]',lambda m:P[m.group(1)],s);open('../index.html','w').write(s)
PY
[ $? -eq 0 ] || exit 1
if grep -q '{{' ../index.html; then echo "unexpanded link"; grep -o '{{[^}]*}}' ../index.html | head; fi
ED=$(printf '\342\200\224')  # the em-dash character, written as bytes so this file contains none
if grep -q "$ED" ../index.html; then echo "EM DASH FOUND"; grep -n -o ".\{30\}$ED.\{30\}" ../index.html | head; fi
wc -c ../index.html
