#!/bin/sh
R=$(git -C "$(dirname "$0")" rev-parse --show-toplevel 2>/dev/null) && [ -x "$R/.venv/bin/python3" ] && PATH="$R/.venv/bin:$PATH"; export LC_ALL=en_US.UTF-8   # pin repo Python (3.12) and locale (glob order): page hashes depend on both
# Assemble ../index.html from parts/ (lesson 14 of the data curation course, rebuilt in place 2026-12-28; page prefix sy, lesson prefix l14).
# lesson/make_l14.py writes data/facts_all.json (the older page's data/facts.json plus the lesson's facts from data/l14_runs.json) and parts/26_js_l14_data.js;
# lesson/collect_l14.py (run by hand, reads the work folder outside the repo) refreshes data/l14_runs.json. lesson/copy_root.py made parts/30_tab_adv_r.html, 41_*, 42_*.
# HTML: 01_head (the course's current template look), 02_split, 03_l14_css (the lesson), 04_old_css (the older Reading styles, now for both tabs), 10_header,
# 20_read_*.html (the lesson), 30_tab_adv_*.html (Advanced: A0 the lesson in depth, A1 the older sections, A2 the root's copies; the old section 7, model collapse, moved to lesson 15's Advanced A1 on 2026-12-31), 33 Diversity meter, 39 Further reading.
# JS: data/syn_data.json as window.SY, then every *.js in parts/ in file-name order, each in its own <script>, 99_js_tabs.js last
# (21 the RD template, 22 to 25_sy the 2D figures, 25_js_s3 the 3D renderer v2, 26 to 28 the 3D scenes, 33 the Diversity meter).
# Prose numbers are written @@key@@ and filled from data/facts.json (made by build_data.py from the recorded runs);
# a fact whose run is pending stays unfilled and is reported.
# Links may be written {{text|url}} (url may be n:<notion id>, or #t-<tab> for a link to a tab); plain <a> tags pass through.
cd "$(dirname "$0")"
python3 lesson/make_l14.py > /dev/null || { echo "make_l14 failed"; exit 1; }
{ cat parts/01_head.html parts/02_split.html parts/03_l14_css.html parts/04_old_css.html parts/10_header.html
  for f in parts/20_read_*.html; do cat "$f"; done
  for f in parts/3*_tab_*.html; do cat "$f"; done
  echo '<div id="jsErr" hidden style="margin:12px 0;padding:10px 12px;border:1px solid #c2703a;border-radius:8px;font:13px/1.5 ui-monospace,Menlo,monospace;white-space:pre-wrap"></div>'
  cat parts/05z_errbox.js.html
  printf '<script>/* data/syn_data.json */\nwindow.SY='; cat data/syn_data.json; printf ';\n</script>\n'
  for f in parts/*.js; do [ "$(basename $f)" = 99_js_tabs.js ] && continue; echo "<script>/* $(basename $f) */"; cat "$f"; echo '</script>'; done
  echo "<script>/* 99_js_tabs.js */"; cat parts/99_js_tabs.js; echo '</script>'
  echo '</div></body></html>'; } | perl -CSD -MJSON::PP -pe '
BEGIN{local $/;open(my $fh,"<","data/facts_all.json") or die;$F=JSON::PP->new->utf8(0)->decode(<$fh>);}
s/\@\@([A-Za-z0-9_]+)\@\@/exists $F->{$1}?$F->{$1}:"\@\@$1\@\@"/ge;
s/\{\{([^|{}]+)\|([^{}]+)\}\}/my($t,$u)=($1,$2);if($u=~m{^#(t-[\w-]+)$}){"<a href=\"#\" data-tab=\"$1\">$t<\/a>"}else{$u=~s{^n:}{https:\/\/app.notion.com\/p\/};"<a href=\"$u\" target=\"_blank\" rel=\"noopener noreferrer\">$t<\/a>"}/ge;
' > ../index.html
if grep -q '{{' ../index.html; then echo "unexpanded link"; grep -o '{{[^}]*}}' ../index.html | head; fi
if grep -q '@@[A-Za-z0-9_]*@@' ../index.html; then echo "UNFILLED FACT"; grep -o '@@[A-Za-z0-9_]*@@' ../index.html | sort | uniq -c; fi
if grep -q 'PENDING(' ../index.html; then echo "PENDING:"; grep -o 'PENDING([a-z_0-9]*)' ../index.html | sort | uniq -c; fi
ED=$(printf '\342\200\224')  # the em-dash character, written as bytes so this file contains none
if grep -q "$ED" ../index.html; then echo "EM DASH FOUND"; grep -n -o ".\{30\}$ED.\{30\}" ../index.html | head; fi
wc -c ../index.html
