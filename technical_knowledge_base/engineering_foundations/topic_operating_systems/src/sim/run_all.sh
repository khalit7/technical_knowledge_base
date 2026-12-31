#!/bin/sh
# Rebuild everything behind the simulators' checks (the simulators themselves are in lessons 5, 8, 10, 12, 13 and 16).
#   sh run_all.sh [--real] [path to an ostep-homework clone]
# --real re-runs the measurements in Docker (kb-os-lab:1); without it the recorded outputs in real/out are kept.
# Without a clone path, OSTEP's homework is cloned into a temporary directory (pinned commit afb36ca8).
set -e
cd "$(dirname "$0")"
if [ "$1" = "--real" ]; then sh real/run_real.sh; shift; fi
OSTEP="$1"
if [ -z "$OSTEP" ]; then
  OSTEP="$(mktemp -d)/ostep-homework"
  git clone -q https://github.com/remzi-arpacidusseau/ostep-homework.git "$OSTEP"
  git -C "$OSTEP" checkout -q afb36ca8ddbf81d847d18f6bd18a87f0a18667f2
fi
python3 make_ref.py
python3 check_ostep.py "$OSTEP"
node check_js.mjs
