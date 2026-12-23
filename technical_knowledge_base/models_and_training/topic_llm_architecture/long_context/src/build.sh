#!/bin/sh
R=$(git -C "$(dirname "$0")" rev-parse --show-toplevel 2>/dev/null) && [ -x "$R/.venv/bin/python3" ] && PATH="$R/.venv/bin:$PATH"; export LC_ALL=en_US.UTF-8   # pin repo Python (3.12) and locale (glob order): page hashes depend on both
# Assemble ../index.html from parts/. Copy this file to <page folder>/src/build.sh; it needs no edits for the standard layout.
# What to change for a new page: nothing here unless the layout differs. Set the <title> in parts/01_head.html,
# the storage key in parts/99_js_tabs.js, and add a tex2mathml pass (below, commented) only if the page has LaTeX.
# HTML order: 01_head, 10_header (title and tab bar), 20_read.html if present, then 20_read_*.html (Reading tab, byte order:
#   name the first part 20_read_a.html and the closing part 20_read_z.html), then 3*_tab_*.html (one group per tab, file-name order).
# A part may carry its own <style>; a tab's CSS is scoped under its tab id (#t-<tab> ...).
# JS: every *.js in parts/ in file-name order, each in its own <script> so one failing part cannot stop the others;
#   99_js_tabs.js (the tab wiring) last. The hidden #jsErr box and the error handler (05z_errbox.js.html) come before the scripts.
# Links: {{text|url}} becomes an external link (new tab); url may be n:<notion id> (a Notion page) or #t-<tab> (switches tab).
#   Plain <a> tags pass through untouched.
# Never put a literal backslash-n through echo here; keep such snippets in part files and cat them.
cd "$(dirname "$0")" || exit 1
# Lesson 7 (2026-12-22): lesson7/make_l7_data.py writes parts/22_js_l7_data.js (the lesson's figures) and lesson7/out/prose.json
# (every number the lesson's text quotes, as @@key@@ placeholders filled in below) from the recorded outputs in lesson7/out/.
python3 lesson7/make_l7_data.py || exit 1
P=parts
reads=$(ls $P/20_read_*.html 2>/dev/null | LC_ALL=C sort)
tabs=$(ls $P/3*_tab_*.html 2>/dev/null | LC_ALL=C sort)
js=$(ls $P/*.js 2>/dev/null | LC_ALL=C sort)
{ cat $P/01_head.html
  [ -f $P/02_split.html ] && cat $P/02_split.html
  cat $P/10_header.html
  [ -f $P/20_read.html ] && cat $P/20_read.html
  for f in $reads; do cat "$f"; done
  for f in $tabs; do cat "$f"; done
  echo '<div id="jsErr" hidden style="margin:12px 0;padding:10px 12px;border:1px solid #c2703a;border-radius:8px;font:13px/1.5 ui-monospace,Menlo,monospace;white-space:pre-wrap"></div>'
  cat $P/05z_errbox.js.html
  echo "<script>/* world_draw.js (the LLM training course's shared figures, read-only) */"; cat ../../../topic_llm_training_and_post_training/src/world/world_draw.js; echo '</script>'
  for f in $js; do [ "$(basename "$f")" = 99_js_tabs.js ] && continue; echo "<script>/* $(basename "$f") */"; cat "$f"; echo '</script>'; done
  echo "<script>/* 99_js_tabs.js */"; cat $P/99_js_tabs.js; echo '</script>'
  echo '</body></html>'; } | perl -CSD -pe '
s/\{\{([^|{}]+)\|([^{}]+)\}\}/my($t,$u)=($1,$2);if($u=~m{^#(t-[\w-]+)$}){"<a href=\"#\" data-tab=\"$1\">$t<\/a>"}else{$u=~s{^n:}{https:\/\/app.notion.com\/p\/};"<a href=\"$u\" target=\"_blank\" rel=\"noopener noreferrer\">$t<\/a>"}/ge;
' > ../index.html
python3 - <<'PY' || exit 1
import json,re
s=open('../index.html').read();P=json.load(open('lesson7/out/prose.json'))
miss=sorted(set(k for k in re.findall(r'@@(\w+)@@',s) if k not in P))
import os
if miss and not os.environ.get('L7_DRAFT'): raise SystemExit('no recorded number for '+', '.join(miss))
open('../index.html','w').write(re.sub(r'@@(\w+)@@',lambda m:str(P.get(m.group(1),'??')),s))
PY
# LaTeX pages only: convert \( \) and \[ \] to MathML at build time (fails loudly on a bad formula).
# R=$(git rev-parse --show-toplevel); node "$R/html_utils/tex2mathml.mjs" < ../index.html > ../index.tmp && mv ../index.tmp ../index.html
if grep -q '{{' ../index.html; then echo "unexpanded link"; grep -o '{{[^}]*}}' ../index.html | head; fi
ED=$(printf '\342\200\224')  # the em-dash character, written as bytes so this file contains none
if grep -q "$ED" ../index.html; then echo "EM DASH FOUND"; grep -n -o ".\{30\}$ED.\{30\}" ../index.html | head; fi
wc -c ../index.html
python3 - <<'PY'
import re
s=open('../index.html').read()
def rt(a,b):
    r=re.sub(r'<script.*?</script>|<style.*?</style>|<svg.*?</svg>','',s[s.index(a):s.index(b)],flags=re.S)
    det=' '.join(re.findall(r'<details.*?</details>',r,flags=re.S));r=re.sub(r'<details.*?</details>',' ',r,flags=re.S)
    return len(re.sub(r'<[^>]+>',' ',r).split()),len(re.sub(r'<[^>]+>',' ',det).split())
w,dw=rt('id="t-read"','id="t-adv"');aw,adw=rt('id="t-adv"','id="t-kv"')
print('reading words',w,round(w/230),'closed',dw,round(dw/230),'| advanced words',aw,round(aw/230),'closed',adw,round(adw/230))
PY
