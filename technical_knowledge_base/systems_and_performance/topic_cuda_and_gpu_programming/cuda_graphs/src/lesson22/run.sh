#!/bin/bash
# Builds and runs the programs of lesson 22 on card 0 and keeps the text in out/. Needs CARD_NAME (the lock's name) and the course's tools (~/kb_data/cuda/env.sh).
# usage: bash run.sh [graph|fixed|outside|bill|line|gpt|inside|sizes|stale|tools|text|ask|server|step_size|extra|modes|printed]   (nothing: all but printed). printed: build the page first; it cuts the listings out of the built page and runs them (printed.py).
. ~/kb_data/cuda/env.sh; H=$(cd "$(dirname "$0")" && pwd); B=~/kb_data/cuda/review_work/l22/build; mkdir -p "$B" "$H/out"; cd "$B"; what=${*:-graph fixed outside bill line gpt inside sizes stale text ask server step_size extra modes tools}
clean() { grep -v '^USDT\|Warning\|^  super\|^  warnings' | sed -E 's#/[^ "]*/(site-packages|lesson22)/#.../#g'; }
one() { card "$@" 2> err.txt | clean; r=${PIPESTATUS[0]}; [ $r = 0 ] || tail -5 err.txt >&2; return $r; }
starts() { k=$1; shift; for s in $(seq $k); do echo "start $s"; one "$@" || exit 1; done; }
keep() { "${@:2}" > "$B/$1.txt" && cp "$B/$1.txt" "$H/out/$1.txt" && echo "$1 done"; }
make_() { nvcc -O3 -arch=sm_120 -std=c++17 "$H/$1.cu" -o $1 || exit 1; }
graph() { nvcc -arch=sm_120 "$H/graph.cu" -o graph && starts 3 ./graph; }
fixed() { make_ fixed; starts 3 ./fixed; }
outside() { nvcc -arch=sm_120 "$H/outside.cu" -o outside; sed 's/cudaStreamCreateWithFlags(&s, cudaStreamNonBlocking)/cudaStreamCreate(\&s)/' "$H/outside.cu" > outside_plain.cu; nvcc -arch=sm_120 outside_plain.cu -o outside_plain; echo "== NonBlocking"; starts 3 ./outside; echo "== plain"; one ./outside_plain; true; }
bill() { make_ bill; starts 3 ./bill 100; }
line() { make_ line; rm -f line.sqlite line.nsys-rep; tline profile --cuda-graph-trace=node -o line ./line > line.log 2>&1 || return 1; nsys_=$KC/tools/nsight_compute/host/target-linux-x64/nsys; "$nsys_" export --type sqlite -o line.sqlite line.nsys-rep >> line.log 2>&1; python "$H/line.py" line.sqlite; }
py() { starts 3 python "$H/$1.py"; }
stale() { for a in train eval; do echo "== $a"; starts 2 python "$H/stale.py" $a; done; }
course() { cp "$H/$1" . ; export PYTHONPATH=$(cd "$H/../../../../topic_pytorch_ecosystem/src/model" && pwd); starts 3 python "$1"; }
text() { course write_text.py; }
server() { course server.py; }
modes() { make_ modes; one ./modes; }
tools() { nvcc --version | sed -n 4p; python -c 'import torch; print("torch", torch.__version__)'; nvidia-smi -i 0 --query-gpu=name,driver_version --format=csv,noheader; date +%F; }
for w in $what; do case $w in gpt|inside|sizes|ask|step_size|extra) keep $w py $w;; printed) python "$H/printed.py";; *) keep $w $w;; esac; done
