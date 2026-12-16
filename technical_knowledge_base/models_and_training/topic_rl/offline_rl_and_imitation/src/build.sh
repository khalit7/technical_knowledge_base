#!/bin/sh
R=$(git -C "$(dirname "$0")" rev-parse --show-toplevel 2>/dev/null) && [ -x "$R/.venv/bin/python3" ] && PATH="$R/.venv/bin:$PATH"; export LC_ALL=en_US.UTF-8   # pin repo Python (3.12) and locale (glob order): page hashes depend on both
# Assemble ../index.html from parts/. Run with bash.
# HTML: 01_head, 02_css, 02_split (the split layout, skill template), 10_header (title and tab bar), 20_read_*.html (the lesson, Reading tab),
# then 3x_tab_*.html in byte order (31_tab_adv_*: the Advanced tab, the page's Reading tab until 2026-12-16; 32_tab_d4rl: D4RL results; 39_tab_more: Further reading).
# JS: the course's world (../../src/world: world.js, world_draw.js), then every *.js in parts/ in byte order, each in its own <script>, 99_js_tabs.js last.
# Links are written {{text|url}} (url may be n:<notion id>, #t-<tab> for a link to a tab, or #t-<tab>/<element id> for a place in it).
# The lesson's data part (parts/40_js_l7_0data.js) is written by src/l7_numbers.py (python3 l7_numbers.py, about 10 s); check_numbers.py checks the prose against it.
cd "$(dirname "$0")"
{ cat parts/01_head.html parts/02_css.html parts/02_split.html parts/10_header.html $(LC_ALL=C ls parts/20_read_*.html)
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
# Reading time: measured with html_utils/audit_pages.mjs (core and closed details apart) and written by hand in 10_header.html and 39_tab_more.html.
if grep -q '{{' ../index.html; then echo "unexpanded link"; grep -o '{{[^}]*}}' ../index.html | head; fi
ED=$(printf '\342\200\224')  # the em-dash character, written as bytes so this file contains none
if grep -q "$ED" ../index.html; then echo "EM DASH FOUND"; grep -n -o ".\{30\}$ED.\{30\}" ../index.html | head; fi
wc -c ../index.html
