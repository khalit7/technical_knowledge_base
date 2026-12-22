#!/bin/bash
R=$(git -C "$(dirname "$0")" rev-parse --show-toplevel 2>/dev/null) && [ -x "$R/.venv/bin/python3" ] && PATH="$R/.venv/bin:$PATH"; export LC_ALL=en_US.UTF-8   # pin repo Python (3.12) and locale (glob order): page hashes depend on both
# Assemble ../index.html from parts/. Copy this file to <page folder>/src/build.sh; it needs no edits for the standard layout.
# This page adds to the template: 03_ev_css.html, the course's world scripts, [[top//bottom]] for a stacked fraction (with a hidden
# slash and brackets, so it reads and copies as text), page_text.py ($maths$, small matrices, the code and its real output).
# HTML order: 01_head, 10_header (title and tab bar), 20_read.html if present, then 20_read_*.html (Reading tab, byte order:
#   name the first part 20_read_a.html and the closing part 20_read_z.html), then 3*_tab_*.html (one group per tab, file-name order).
# A part may carry its own <style>; a tab's CSS is scoped under its tab id (#t-<tab> ...).
# JS: the list below, each in its own <script> so one failing part cannot stop the others;
#   99_js_tabs.js (the tab wiring) last. 30_js_data.js is written by mk_data.py from inputs/, 23_js_ev_data.js by compute.py. The hidden #jsErr box and the error handler (05z_errbox.js.html) come before the scripts.
# Links: {{text|url}} becomes an external link (new tab); url may be n:<notion id> (a Notion page) or #t-<tab> (switches tab).
#   Plain <a> tags pass through untouched.
# Never put a literal backslash-n through echo here; keep such snippets in part files and cat them.
cd "$(dirname "$0")" || exit 1
P=parts
reads=$(ls $P/20_read_*.html 2>/dev/null | LC_ALL=C sort)
tabs=$(ls $P/3*_tab_*.html 2>/dev/null | LC_ALL=C sort)
# the scripts in this order: helpers, data and engine; the Advanced tab's figures between 38 and 49; the lab (51, on 40's data); the lesson's figures; the 3D scenes
js=""; for n in 21_js_rd_common 22_js_rd_fmt 30_js_data 31_js_core 38_js_adv_on 40_js_rd_basic 41_js_rd_cal 42_js_rd_text 44_js_rd_rp 45_js_rd_reg 46_js_rd_rank 53_js_text 49_js_adv_off 51_js_thr 23_js_ev_data 24_js_ev_figs 25_js_s3 35_js_sc_thr 36_js_sc_rank 37_js_sc_ppl; do js="$js $P/$n.js"; done
{ cat $P/01_head.html
  [ -f $P/02_split.html ] && cat $P/02_split.html
  cat $P/03_ev_css.html
  python3 page_text.py $P/10_header.html $reads $tabs || touch ../failed
  echo '<div id="jsErr" hidden style="margin:12px 0;padding:10px 12px;border:1px solid #c2703a;border-radius:8px;font:13px/1.5 ui-monospace,Menlo,monospace;white-space:pre-wrap"></div>'
  cat $P/05z_errbox.js.html
  WD=../../src/world   # the course's shared drawings (MLW)
  for f in $WD/world_draw.js; do echo "<script>/* world: $(basename $f) */"; cat "$f"; echo '</script>'; done
  for f in $js; do [ "$(basename "$f")" = 99_js_tabs.js ] && continue; echo "<script>/* $(basename "$f") */"; cat "$f"; echo '</script>'; done
  echo "<script>/* 99_js_tabs.js */"; cat $P/99_js_tabs.js; echo '</script>'
  echo '</body></html>'; } | perl -CSD -pe '
s/\{\{([^|{}]+)\|([^{}]+)\}\}/my($t,$u)=($1,$2);if($u=~m{^#(t-[\w-]+)$}){"<a href=\"#\" data-tab=\"$1\">$t<\/a>"}else{$u=~s{^n:}{https:\/\/app.notion.com\/p\/};"<a href=\"$u\" target=\"_blank\" rel=\"noopener noreferrer\">$t<\/a>"}/ge;
s{\[\[([^\[\]]+?)//([^\[\]]+?)\]\]}{<span class="fr"><span class="nu">$1<span class="vh"> / (</span></span><span class="de">$2<span class="vh">)</span></span></span>}g if !/<pre/;
' > ../index.html || exit 1
[ -f ../failed ] && { rm ../failed; echo 'page_text.py failed'; exit 1; }
if grep -q '{{' ../index.html; then echo "unexpanded link"; grep -o '{{[^}]*}}' ../index.html | head; fi
ED=$(printf '\342\200\224')  # the em-dash character, written as bytes so this file contains none
if grep -q "$ED" ../index.html; then echo "EM DASH FOUND"; grep -n -o ".\{30\}$ED.\{30\}" ../index.html | head; fi
wc -c ../index.html
