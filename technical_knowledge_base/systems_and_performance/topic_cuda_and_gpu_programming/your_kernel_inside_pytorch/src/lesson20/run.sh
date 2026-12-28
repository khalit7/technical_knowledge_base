#!/bin/bash
# Builds and runs the programs of lesson 20 on card 0 and keeps the text in out/. Needs CARD_NAME (the lock's name) and the course's tools (~/kb_data/cuda/env.sh).
# usage: bash run.sh [build|first|stack|library|sometimes|crash|every|forgot|wide|inside|package|nudge32|opcheck|pieces|by_type|square_back|one_row|way_back|train|write|compiled|shop|safe|step|stepc|alone|tools|listings (after build.sh of the page)]   (nothing: all)
# The page's programs run as printed, in a folder outside the repository, with gpt.py, page.py and alice.txt of the PyTorch course's lesson 7. TORCH_EXTENSIONS_DIR is where PyTorch puts what it builds.
. ~/kb_data/cuda/env.sh; H=$(cd "$(dirname "$0")" && pwd); B=~/kb_data/cuda/review_work/l20/build; P="$H/../../../../topic_pytorch_ecosystem"; mkdir -p "$B" "$H/out"; cd "$H"
export TORCH_EXTENSIONS_DIR=$B/ext TORCH_CUDA_ARCH_LIST=12.0+PTX
cp -u *.py *.cu crash.sh stack.gdb "$B"; cp -u "$P"/a_small_gpt/src/lesson7/code/{gpt,page}.py "$B"; cp "$P/src/model/data.txt" "$B/alice.txt"; sed '/^\/\/ -* names, and the slot/,$d' mine.cu > "$B/k.h"; cmp -s "$B/k.h" "$B/mine_kernels.h" || cp "$B/k.h" "$B/mine_kernels.h"; cd "$B"
clean() { grep -vE '^(USDT|acquired|released)|No CUDA runtime is found|^W[0-9]{4} |UserWarning: TRITON|warn_once\(FP_FUSION' | sed -E "s#$HOME/[^ ]*/##g; s#/[^ ]*/site-packages/##g"; }
# exit 3 or 4 of the lock: the card is used by somebody else, try again later
keep() { o=$1; shift; for t in $(seq 25); do "$@" > "$B/$o.raw" 2>&1; r=$?; [ $r = 3 ] || [ $r = 4 ] || break; sleep 15; done; [ $r = 3 ] && { echo "$o: card busy"; return 1; }; clean < "$B/$o.raw" > "$H/out/$o.txt"; echo "== $o ($r)"; tail -${SHOW:-14} "$H/out/$o.txt" | cut -c1-200; }
three() { o=$1; shift; : > "$B/$o.raw"; for s in 1 2 3; do for t in $(seq 25); do "$@" > "$B/$o.one" 2>&1; r=$?; [ $r = 3 ] || [ $r = 4 ] || break; sleep 15; done; [ $r = 0 ] || { echo "$o failed ($r)"; tail -3 "$B/$o.one"; return 1; }; echo "start $s" >> "$B/$o.raw"; cat "$B/$o.one" >> "$B/$o.raw"; done; clean < "$B/$o.raw" > "$H/out/$o.txt"; echo "== $o"; cut -c1-220 "$H/out/$o.txt"; }
for w in ${*:-build first stack library sometimes crash every forgot wide inside package pieces by_type square_back nudge32 opcheck one_row way_back train write compiled shop safe step stepc alone tools}; do case $w in
build) CUDA_VISIBLE_DEVICES= nice -n 15 python -c "
from build import load_mine
for n, f in (('first', 'first.cu'), ('mine', 'mine.cu'), ('shop', 'shop.cu'), ('visible', 'visible.cu'), ('fast', 'rule.cu')): load_mine(n, f); print('built', n, flush=True)" 2>&1 | clean;;
first) mkdir -p "$B/ext0"; CUDA_VISIBLE_DEVICES= TORCH_EXTENSIONS_DIR=$B/ext0 python -c "from torch.utils.cpp_extension import load; load('first', ['first.cu'], is_python_module=False)" 2>/dev/null; TORCH_EXTENSIONS_DIR=$B/ext0 keep first card python try_first.py;;
stack) keep stack card timeout 80 gdb -q -batch -x stack.gdb --args python stack.py; grep -E '^#' "$H/out/stack.txt" | sed -E 's/ \(\) from .*//; s/^(#[0-9]+) +0x[0-9a-f]+ in /\1 /' | tail -11 | cut -c1-260 > "$B/s.txt"; cp "$B/s.txt" "$H/out/stack.txt";;
library) { ls "$CUDA_HOME/lib" | grep 'libcudart\.'; for d in ext0 ext; do echo "== $d"; nm -D "$(find $d/first -name 'first*.so' | head -1)" | grep -E ' U .*cuda(GetLastError|RegisterFunction|GetKernel|LaunchKernel)'; done; } > "$H/out/library.txt"; cat "$H/out/library.txt";;
sometimes) three sometimes card python sometimes.py first; three sometimes_mine card python sometimes.py mine;;
listings) L="$B/cut"; rm -rf "$L" "$B/extc"; mkdir -p "$L"; cp "$B"/{gpt,page}.py "$B/alice.txt" "$L"; printf '#!/bin/bash\n. ~/kb_data/cuda/env.sh; for t in $(seq 25); do card "$@"; r=$?; [ $r = 3 ] || [ $r = 4 ] || exit $r; sleep 10; done\n' > "$B/lock.sh"; chmod +x "$B/lock.sh"; TORCH_EXTENSIONS_DIR="$B/extc" python3 -B "$H/check_listings.py" "$L" "$B/lock.sh" 2>&1 | clean > "$H/out/listings.txt"; cat "$H/out/listings.txt";;
crash) keep crash card bash crash.sh; keep reuse card python reuse.py;;
wide) three wide card python wide.py;;
inside) three inside card python inside.py;;
package) rm -rf pk; mkdir pk; cp setup.py mine.cu pk/; (cd pk; CUDA_VISIBLE_DEVICES= nice -n 15 python setup.py build_ext --inplace > log 2>&1; ls *.so; keep package card python -c "import glob, torch; torch.ops.load_library(glob.glob('mine_ops*.so')[0]); print(torch.ops.mine.square(torch.tensor([3., 5.], device='cuda')))");;
train) keep train card python train.py;;
step) three step card python measure.py plain;;
stepc) three stepc card python measure.py compiled;;
alone) three alone card python measure.py alone;;
shop) keep shop card python shop_check.py;;
safe) PYTORCH_NO_CUDA_MEMORY_CACHING=1 keep safe memcheck --padding 4096 python by_size.py;;
tools) { nvcc --version | sed -n 4p; nvidia-smi -i 0 --query-gpu=name,driver_version --format=csv,noheader; python -c 'import torch; print("torch", torch.__version__)'; date +%F; } > "$H/out/tools.txt"; cat "$H/out/tools.txt";;
*) keep $w card python $w.py;;
esac; done
