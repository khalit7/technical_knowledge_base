#!/bin/bash
R=$(git -C "$(dirname "$0")" rev-parse --show-toplevel 2>/dev/null) && [ -x "$R/.venv/bin/python3" ] && PATH="$R/.venv/bin:$PATH"; export LC_ALL=en_US.UTF-8   # pin repo Python (3.12) and locale (glob order): page hashes depend on both
# Assemble ../index.html from parts/ (lesson 13 of the ML fundamentals course).
# HTML: 01_head, 02_split, 03_sm_css (the lesson's classes), 10_header, 20_read_a to _e (Reading tab), 30_tab_adv_a to _c (Advanced: the Reading tab
# from before the course, with its ids) and _d (the lesson's runs), 31_tab_vec (Word vectors), 39_tab_more (Further reading).
# page_text.py ($maths$, the code and its real output) runs on the header and the Reading parts only; the older parts pass through untouched.
# JS: the course's world drawings (MLW), then each part in its own <script>, the 3D renderer and scenes, the tab wiring (99_js_tabs.js) last.
# 21_js_data.js is written by export_data.py (the older figures), 22_js_sm_data.js by compute.py figs (the lesson's). 21_js_rd_common.js and 99_js_tabs.js are the
# course's (figures on more than one tab; a link to any id opens its tab). The scene 36 and its engine 25_js_s2s.js draw section 7 of the lesson, the other scenes the Advanced tab.
# Links may be written {{text|url}} (url may be n:<notion id>, #t-<tab> for a link to a tab); plain <a> tags pass through.
cd "$(dirname "$0")" || exit 1
P=parts
python3 -B export_data.py || exit 1
{ cat $P/01_head.html $P/02_split.html $P/03_sm_css.html
  python3 -B page_text.py $P/10_header.html $P/20_read_*.html || touch ../failed
  cat $P/30_tab_adv_*.html $P/31_tab_vec.html $P/39_tab_more.html
  echo '<div id="jsErr" hidden style="margin:12px 0;padding:10px 12px;border:1px solid #c2703a;border-radius:8px;font:13px/1.5 ui-monospace,Menlo,monospace;white-space:pre-wrap"></div>'
  cat $P/05z_errbox.js.html
  WD=../../src/world   # the course's shared drawings (MLW)
  echo "<script>/* world: world_draw.js */"; cat $WD/world_draw.js; echo '</script>'
  for f in 21_js_data.js 21_js_rd_common.js 22_js_sm_data.js 23_js_sm_figs.js 22_js_cells.js 23_js_mem.js 24_js_memres.js 25_js_s2s.js 27_js_s2sres.js 28_js_wavecfg.js 29_js_rdnums.js 31_js_vec.js 32_js_hero.js 33_js_grad.js \
           25_js_s3.js 34_js_sc_rnn.js 35_js_sc_lstm.js 36_js_sc_s2s.js 37_js_sc_wave.js 99_js_tabs.js; do echo "<script>/* $f */"; cat "$P/$f"; echo '</script>'; done
  echo '</div></body></html>'; } | perl -CSD -pe '
s/\{\{([^|{}]+)\|([^{}]+)\}\}/my($t,$u)=($1,$2);if($u=~m{^#(t-[\w-]+)$}){"<a href=\"#\" data-tab=\"$1\">$t<\/a>"}else{$u=~s{^n:}{https:\/\/app.notion.com\/p\/};"<a href=\"$u\" target=\"_blank\" rel=\"noopener noreferrer\">$t<\/a>"}/ge;
' > ../index.html || exit 1
[ -f ../failed ] && { rm ../failed; echo 'page_text.py failed'; exit 1; }
if grep -q '{{' ../index.html; then echo "unexpanded link"; grep -o '{{[^}]*}}' ../index.html | head; fi
if grep -q '%%' ../index.html; then echo "unfilled number"; grep -o '%%[A-Z0-9]*%%' ../index.html | head; fi
ED=$(printf '\342\200\224')  # the em-dash character, written as bytes so this file contains none
if grep -q "$ED" ../index.html; then echo "EM DASH FOUND"; grep -n -o ".\{30\}$ED.\{30\}" ../index.html | head; fi
wc -c ../index.html
# Reading times: measured by html_utils/audit_pages.mjs (230 words a minute, closed details apart) and written here by hand after each rebuild.
RT_CORE=34; RT_DET=8; RT_ADV=31
sed -i "s/RT_CORE/$RT_CORE/;s/RT_DET/$RT_DET/;s/RT_ADV/$RT_ADV/" ../index.html
echo "reading $RT_CORE min plus $RT_DET closed; Advanced $RT_ADV"
