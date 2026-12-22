#!/bin/bash
R=$(git -C "$(dirname "$0")" rev-parse --show-toplevel 2>/dev/null) && [ -x "$R/.venv/bin/python3" ] && PATH="$R/.venv/bin:$PATH"; export LC_ALL=en_US.UTF-8   # pin repo Python (3.12) and locale (glob order): page hashes depend on both
# Assemble ../index.html from parts/ (lesson 10 of the ML fundamentals course).
# HTML: 01_head, 02_css, 02_split, 03_rg_css (the lesson's classes), 10_header, 20_read_* (Reading tab), 30_tab_adv_a to _c (Advanced: the Reading tab from before the course,
# with its ids), 50_tab_path (Coefficient paths), 70_tab_more. page_text.py ($maths$, the code and its real output) runs on the header and the Reading parts only.
# JS: the course's world drawings (MLW), helpers, then the older figures between 22_js_adv_on and 61_js_adv_off (they draw on the Advanced tab), the lesson's data and figures, the tab wiring last.
# Generated parts: 20_js_diab.js (mk_diabetes.py), 30_js_digits.js (train_digits.py), 70_js_rg_data.js (compute.py page).
# Links may be written {{text|url}} (url may be n:<notion id>, or #t-<tab> for a link to a tab); plain <a> tags pass through.
cd "$(dirname "$0")" || exit 1
P=parts
{ cat $P/01_head.html $P/02_css.html $P/02_split.html $P/03_rg_css.html
  python3 -B page_text.py $P/10_header.html $P/20_read_*.html || touch ../failed
  cat $P/30_tab_adv_*.html $P/50_tab_path.html $P/70_tab_more.html
  echo '<div id="jsErr" hidden style="margin:12px 0;padding:10px 12px;border:1px solid #c2703a;border-radius:8px;font:13px/1.5 ui-monospace,Menlo,monospace;white-space:pre-wrap"></div>'
  cat $P/05z_errbox.js.html
  WD=../../src/world   # the course's shared drawings (MLW)
  echo "<script>/* world: world_draw.js */"; cat $WD/world_draw.js; echo '</script>'
  for n in 20_js_diab 21_js_rd_common 22_js_adv_on 21_js_core 22_js_common 23_js_plot 26_js_wd_sim 30_js_digits 25_js_s3 33_js_sc_ge 34_js_sc_wd 35_js_sc_dr 25_js_hero 40_js_geo 41_js_dropanim 42_js_effects 44_js_aug 50_js_path 60_js_drop 61_js_adv_off 70_js_rg_data 71_js_rg_figs 99_js_tabs; do echo "<script>/* $n.js */"; cat $P/$n.js; echo '</script>'; done
  echo '</div></body></html>'; } | perl -CSD -pe '
s/\{\{([^|{}]+)\|([^{}]+)\}\}/my($t,$u)=($1,$2);if($u=~m{^#(t-[\w-]+)$}){"<a href=\"#\" data-tab=\"$1\">$t<\/a>"}else{$u=~s{^n:}{https:\/\/app.notion.com\/p\/};"<a href=\"$u\" target=\"_blank\" rel=\"noopener noreferrer\">$t<\/a>"}/ge;
' > ../index.html || exit 1
[ -f ../failed ] && { rm ../failed; echo 'page_text.py failed'; exit 1; }
if grep -q '{{' ../index.html; then echo "unexpanded link"; grep -o '{{[^}]*}}' ../index.html | head; fi
ED=$(printf '\342\200\224')
if grep -q "$ED" ../index.html; then echo "EM DASH FOUND"; grep -n -o ".\{30\}$ED.\{30\}" ../index.html | head; fi
wc -c ../index.html
