#!/bin/sh
R=$(git -C "$(dirname "$0")" rev-parse --show-toplevel 2>/dev/null) && [ -x "$R/.venv/bin/python3" ] && PATH="$R/.venv/bin:$PATH"; export LC_ALL=en_US.UTF-8   # pin repo Python (3.12) and locale (glob order): page hashes depend on both
# Assemble ../index.html from parts/ (lesson 5 of the data curation course, rebuilt in place 2026-12-28; page prefix dp, lesson prefix l5).
# HTML: 01_head (the course's current template look), 02_split (template), 02_style (the older page's styles, used by Advanced),
# 03_l5_css (the lesson), 04_old_css (older template rules the Advanced sections use), 10_header, 20_read_*.html (Reading tab),
# 3*_tab_*.html (Advanced: older sections and the root's Dedup lab copy; Method comparer; Further reading).
# Data: lesson/make_l5.py writes data/facts.json (every @@key@@ in the prose; the build fails on one left unfilled) and
# parts/26_js_l5_data.js; build_data.py writes the older page's data (parts/22_js_data.js).
# JS: every *.js in parts/ in file-name order (36_js_dd_* is the root's Dedup lab, copied), each in its own <script>, 99_js_tabs.js last.
# Links: {{text|url}}, {{text|n:<notion id>}}, {{text|#t-<tab>}}.
cd "$(dirname "$0")"
python3 lesson/make_l5.py >/dev/null || { echo "make_l5 failed"; exit 1; }
python3 build_data.py > /dev/null || { echo "build_data failed"; exit 1; }
{ printf 'window.DP='; cat data/dp_data.json; printf ';\n'; } > parts/22_js_data.js
{ cat parts/01_head.html parts/02_split.html parts/02_style.html parts/03_l5_css.html parts/04_old_css.html parts/10_header.html
  for f in parts/20_read_*.html; do cat "$f"; done
  for f in parts/3*_tab_*.html; do cat "$f"; done
  echo '<div id="jsErr" hidden style="margin:12px 0;padding:10px 12px;border:1px solid #c2703a;border-radius:8px;font:13px/1.5 ui-monospace,Menlo,monospace;white-space:pre-wrap"></div>'
  cat parts/05z_errbox.js.html
  for f in parts/*.js; do [ "$(basename $f)" = 99_js_tabs.js ] && continue; echo "<script>/* $(basename $f) */"; cat "$f"; echo '</script>'; done
  echo "<script>/* 99_js_tabs.js */"; cat parts/99_js_tabs.js; echo '</script>'
  echo '</div></body></html>'; } | perl -CSD -MJSON::PP -pe '
BEGIN{local $/;open(my $fh,"<","data/facts.json") or die;$F=JSON::PP->new->utf8(0)->decode(<$fh>);}
s/\@\@([a-z0-9_]+)\@\@/exists $F->{$1}?$F->{$1}:"\@\@$1\@\@"/ge;
s/\{\{([^|{}]+)\|([^{}]+)\}\}/my($t,$u)=($1,$2);if($u=~m{^#(t-[\w-]+)$}){"<a href=\"#\" data-tab=\"$1\">$t<\/a>"}else{$u=~s{^n:}{https:\/\/app.notion.com\/p\/};"<a href=\"$u\" target=\"_blank\" rel=\"noopener noreferrer\">$t<\/a>"}/ge;
' > ../index.html
if grep -q '{{' ../index.html; then echo "unexpanded link"; grep -o '{{[^}]*}}' ../index.html | head; fi
if grep -q '@@[a-z0-9_]*@@' ../index.html; then echo "UNFILLED FACT"; grep -o '@@[a-z0-9_]*@@' ../index.html | sort | uniq -c; fi
if grep -q 'PENDING(' ../index.html; then echo "PENDING:"; grep -o 'PENDING([a-z_]*)' ../index.html | sort | uniq -c; fi
ED=$(printf '\342\200\224')  # the em-dash character, written as bytes so this file contains none
if grep -q "$ED" ../index.html; then echo "EM DASH FOUND"; grep -n -o ".\{30\}$ED.\{30\}" ../index.html | head; fi
wc -c ../index.html
