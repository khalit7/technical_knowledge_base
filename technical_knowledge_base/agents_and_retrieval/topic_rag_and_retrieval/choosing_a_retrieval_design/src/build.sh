#!/bin/sh
R=$(git -C "$(dirname "$0")" rev-parse --show-toplevel 2>/dev/null) && [ -x "$R/.venv/bin/python3" ] && PATH="$R/.venv/bin:$PATH"; export LC_ALL=en_US.UTF-8   # pin repo Python (3.12) and locale (glob order): page hashes depend on both
# Assemble ../index.html from parts/. HTML: 01_head, 02_split, 03_dz_css, 10_header, 20_read_* (Reading), 3*_tab_* (30 Advanced, 34 Tool map, 39 Further reading). JS: parts/*.js in name order, 99 last.
# @@ROWS_*@@, @@LISTLINE@@: from rows.json (mk_rows.py reads the lessons' result files). @@SINCE@@: map/make_since.py. @@READ@@, @@ADV@@, @@MAP@@: reading_time.json.
# Lesson links: [[L5]] reads "lesson 5", [[L5#vx-which|text]] reads "text". Others: {{text|url}}, url may be n:<notion id> or #t-<tab>.
cd "$(dirname "$0")" || exit 1
P=parts
python3 -B mk_rows.py || exit 1
{ cat $P/01_head.html $P/02_split.html $P/03_dz_css.html $P/10_header.html
  for f in $P/20_read_*.html $P/3*_tab_*.html; do cat "$f"; done
  echo '<div id="jsErr" hidden style="margin:12px 0;padding:10px 12px;border:1px solid #c2703a;border-radius:8px;font:13px/1.5 ui-monospace,Menlo,monospace;white-space:pre-wrap"></div>'
  cat $P/05z_errbox.js.html
  for f in $P/*.js; do [ "$(basename "$f")" = 99_js_tabs.js ] && continue; echo "<script>/* $(basename "$f") */"; cat "$f"; echo '</script>'; done
  echo "<script>/* 99_js_tabs.js */"; cat $P/99_js_tabs.js; echo '</script>'
  echo '</body></html>'; } | python3 -B -c '
import json, re, subprocess, sys
s = sys.stdin.read(); v = {**json.load(open("rows.json")), **json.load(open("reading_time.json")), "SINCE": subprocess.check_output([sys.executable, "-B", "map/make_since.py"], text=True).strip()}
s = re.sub(r"@@([A-Z_]+)@@", lambda m: v[m[1]], s)
L = json.load(open("lessons.json"))
s = re.sub(r"\[\[L(\d+)(#[\w-]+)?(?:\|([^\]]+))?\]\]", lambda m: "<a class=\"ls\" href=\"https://app.notion.com/p/%s%s\" target=\"_blank\" rel=\"noopener noreferrer\">%s</a>" % (L[m[1]], m[2] or "", m[3] or "lesson " + m[1]), s)
def link(m):
    t, u = m[1], m[2]; k = re.fullmatch(r"#(t-[\w-]+)", u)
    return f"<a href=\"#\" data-tab=\"{k[1]}\">{t}</a>" if k else "<a href=\"%s\" target=\"_blank\" rel=\"noopener noreferrer\">%s</a>" % (re.sub("^n:", "https://app.notion.com/p/", u), t)
s = re.sub(r"\{\{([^|{}]+)\|([^{}]+)\}\}", link, s)
for bad in ("{{", "[[L", "@@", chr(0x2014)):
    if bad in s: i = s.index(bad); print("LEFT IN PAGE", repr(s[max(0, i - 40):i + 60]), file=sys.stderr)
sys.stdout.write(s)' > ../index.html
wc -c ../index.html
