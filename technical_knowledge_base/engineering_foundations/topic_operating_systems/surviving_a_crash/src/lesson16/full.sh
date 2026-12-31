#!/bin/bash
# A full disk of 64 MB, in the guest. W=<folder outside the repository> bash full.sh > out/full.txt
. "$(dirname "$0")/lib.sh"; cp "$(dirname "$0")"/*.py $W/
for r in 1 2 3; do echo "START $r"; first 64M "" "$MK; cp /work/job_save.py /work/full.py .; python3 full.py; echo DONE"; sed -e '0,/^GUEST kernel/d' -e '/^DONE/,$d' $W/a.txt; done
rm -f "${W:?}/d.img"
