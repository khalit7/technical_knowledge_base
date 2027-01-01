#!/bin/bash
R=$(git -C "$(dirname "$0")" rev-parse --show-toplevel 2>/dev/null) && [ -x "$R/.venv/bin/python3" ] && PATH="$R/.venv/bin:$PATH"; export LC_ALL=en_US.UTF-8   # pin repo Python (3.12) and locale (glob order): page hashes depend on both
# Assemble ../index.html from parts/ (lesson 18 of the data curation course, rebuilt in place 2026-12-28; page prefix sl, lesson prefix l18).
# HTML: 01_head (the course's current template look), 02_css (the older page's styles, used by Advanced), 02_split (template),
# 03_l18_css (the lesson), 10_header, 20_read_*.html (Reading tab: the lesson), 3*_tab_*.html (Advanced: older sections kept
# unchanged, lesson 19's units, this lesson in depth; Format comparer; Further reading).
# Data: lesson/make_l18.py writes data/facts.json (every @@key@@ in the prose; the build fails on one left unfilled) and
# parts/40_js_l18_0data.js, from data/l18.json (written outside the repo by the lesson's measurement scripts, see src/README.md);
# recompute.py writes the older page's data (data/sl_data.json, embedded as parts/22_js_data.js).
# JS: every *.js in parts/ in file-name order, each in its own <script>, 99_js_tabs.js last.
# Links: {{text|url}}, {{text|n:<notion id>}}, {{text|#t-<tab>}}.
cd "$(dirname "$0")" || exit 1
python3 lesson/make_l18.py >/dev/null || { echo "make_l18 failed"; exit 1; }
python3 recompute.py > /dev/null || { echo "recompute failed"; exit 1; }
{ printf 'window.SL='; cat data/sl_data.json; printf ';\n'; } > parts/22_js_data.js
{ printf 'window.SLMEG='; cat data/meg_l18.json; printf ';\n'; } > parts/22_js_meg.js   # section 6's stepper (lesson/megatron_l18.py)
reads=$(ls parts/20_read_*.html | LC_ALL=C sort)
tabs=$(ls parts/3*_tab_*.html | LC_ALL=C sort)
js=$(ls parts/*.js | LC_ALL=C sort)
{ cat parts/01_head.html parts/02_css.html parts/02_split.html parts/03_l18_css.html parts/10_header.html
  for f in $reads; do cat "$f"; done
  for f in $tabs; do cat "$f"; done
  echo '<div id="jsErr" hidden style="margin:12px 0;padding:10px 12px;border:1px solid #c2703a;border-radius:8px;font:13px/1.5 ui-monospace,Menlo,monospace;white-space:pre-wrap"></div>'
  cat parts/05z_errbox.js.html
  for f in $js; do [ "$(basename $f)" = 99_js_tabs.js ] && continue; echo "<script>/* $(basename $f) */"; cat "$f"; echo '</script>'; done
  echo "<script>/* 99_js_tabs.js */"; cat parts/99_js_tabs.js; echo '</script>'
  echo '</div></body></html>'; } | perl -CSD -MJSON::PP -pe '
BEGIN{local $/;open(my $fh,"<","data/facts.json") or die;$F=JSON::PP->new->utf8(0)->decode(<$fh>);}
s/\@\@([a-z0-9_.]+)\@\@/exists $F->{$1}?$F->{$1}:"\@\@$1\@\@"/ge;
s/\{\{([^|{}]+)\|([^{}]+)\}\}/my($t,$u)=($1,$2);if($u=~m{^#(t-[\w-]+)$}){"<a href=\"#\" data-tab=\"$1\">$t<\/a>"}else{$u=~s{^n:}{https:\/\/app.notion.com\/p\/};"<a href=\"$u\" target=\"_blank\" rel=\"noopener noreferrer\">$t<\/a>"}/ge;
' > ../index.html
fail=0
if grep -q '{{' ../index.html; then echo "unexpanded link"; grep -o '{{[^}]*}}' ../index.html | head; fail=1; fi
if grep -q '@@[a-z0-9_.]*@@' ../index.html; then echo "UNFILLED FACT"; grep -o '@@[a-z0-9_.]*@@' ../index.html | sort | uniq -c; fail=1; fi
if grep -q '>pending<\|pending</' ../index.html; then echo "note: runs pending (numbers shown as pending)"; fi
ED=$(printf '\342\200\224')  # the em-dash character, written as bytes so this file contains none
if grep -q "$ED" ../index.html; then echo "EM DASH FOUND"; grep -n -o ".\{30\}$ED.\{30\}" ../index.html | head; fail=1; fi
wc -c ../index.html
exit $fail
