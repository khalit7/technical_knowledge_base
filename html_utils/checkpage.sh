#!/bin/sh
# usage: sh html_utils/checkpage.sh <page folder>
# Opens every tab of <page folder>/index.html in light at 920 and 1400 px (the split layout shows at 1100 px and wider) and dark at 390 px, checks for text cut off at 390 px (clipcheck.mjs), prints failures,
# then one summary line. A page is publishable only with fail=0, emdash 0, errbox 1, buddy 1 (the AI buddy loader, html_utils/apply_buddy.py) and clipped 0.
# An id used twice in the built HTML also sets fail=1 (ids created by scripts are not checked).
# Screenshots land in <page folder>/.shots/ (gitignored) for you to look at.
H=$(cd "$(dirname "$0")" && pwd)
d="$1"; f="$d/index.html"; [ -f "$f" ] || { echo "no $f"; exit 1; }
mkdir -p "$d/.shots"; fail=0
for t in $(grep -oh 'data-t="t-[a-z0-9-]*"' "$f" | grep -o 't-[a-z0-9-]*' | sort -u); do
  for m in "light 920" "light 1400" "dark 390"; do
    set -- $m
    r=$(node "$H/tabshot.mjs" "$f" "$t" "$1" "$2" "$d/.shots/$t-$1-$2.png" 2>&1 | tail -1)
    case "$r" in *"errors [] sideways false"*) ;; *) echo "FAIL $t $m: $r"; fail=1;; esac
  done
done
# text cut off at phone width (no scrollbar shows it, so the screenshots alone miss it)
c=$(node "$H/clipcheck.mjs" "$f" dark 390 2>&1); cs=$?; clip=$(echo "$c" | grep -o 'clipped [0-9]*' | awk '{s+=$2} END{print s+0}')
[ "$clip" = 0 ] || { echo "$c" | grep -v 'clipped 0$' | sed 's/^/CLIP /'; fail=1; }
[ "$cs" = 0 ] || [ "$clip" != 0 ] || { echo "FAIL clipcheck did not run: $(echo "$c" | tail -1)"; fail=1; }
# ids used twice: a script that looks one up gets the first, so a figure can draw over a whole section
dup=$(python3 -I - "$f" <<'PY'
import sys, collections
from html.parser import HTMLParser
class P(HTMLParser):
    ids = collections.Counter()
    def handle_starttag(self, tag, attrs):
        self.ids.update(v for k, v in attrs if k == "id" and v)
p = P(); p.feed(open(sys.argv[1], encoding="utf-8").read())
print(" ".join(sorted(i for i, n in p.ids.items() if n > 1)))
PY
) || { echo "FAIL duplicate id check did not run"; fail=1; }
[ -z "$dup" ] || { echo "FAIL duplicate ids: $dup"; fail=1; }
# the AI buddy: exactly one loader block
b=$(grep -c '<script id="kb-buddy">' "$f")
[ "$b" = 1 ] || { echo "FAIL assistant: buddy $b (want buddy 1: python3 html_utils/apply_buddy.py $d, then rebuild)"; fail=1; }
echo "$d: tabs $(grep -oh 'data-t="t-[a-z0-9-]*"' "$f" | sort -u | wc -l | tr -d ' '), bytes $(wc -c <"$f" | tr -d ' '), emdash $(grep -c "$(printf '\342\200\224')" "$f"), errbox $(grep -c 'id="jsErr"' "$f"), buddy $(grep -c '<script id="kb-buddy">' "$f"), scripts $(grep -o '<script' "$f" | wc -l | tr -d ' '), clipped $clip, fail=$fail"
[ $fail = 0 ]
