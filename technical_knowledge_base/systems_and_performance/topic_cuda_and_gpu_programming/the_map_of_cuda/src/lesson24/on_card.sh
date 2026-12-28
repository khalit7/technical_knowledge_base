# run by run.sh under the card's lock: all programs that need the card for a moment. $1: folder of the programs
B=$1
for f in batches batches_right; do echo "== $f"; $B/$f; done
echo "== largest_right"; for s in 1 2 3; do $B/largest_right; done
echo "== batches log"; CUDA_LOG_FILE=stdout $B/batches
echo "== largest"; for s in 1 2 3; do $B/largest; done
echo "== largest blocking"; CUDA_LAUNCH_BLOCKING=1 $B/largest
echo "== largest racecheck"; $KC/tools/cuda_sanitizer_api/compute-sanitizer/compute-sanitizer --tool racecheck $B/largest | tail -2
echo "== largest initcheck"; $KC/tools/cuda_sanitizer_api/compute-sanitizer/compute-sanitizer --tool initcheck $B/largest | tail -1
echo "== no_barrier"; for s in 1 2 3; do $B/no_barrier; done
echo "== no_barrier racecheck"; $KC/tools/cuda_sanitizer_api/compute-sanitizer/compute-sanitizer --tool racecheck $B/no_barrier | tail -2
echo "== largest 1"; for s in 1 2 3; do $B/largest 1; done
echo "== halvings 5"; $B/halvings 5
echo "== halvings 88"; $B/halvings 88
echo "== halvings_right 100"; $B/halvings_right 100
echo "== halvings 100"; timeout 6 $B/halvings 100 & sleep 4; echo "smi $(nvidia-smi -i 0 --query-gpu=utilization.gpu,power.draw --format=csv,noheader)"; wait $!; echo "timeout: $?"
echo "== halvings 5 afterwards"; $B/halvings 5
echo "== barrier"; timeout 6 $B/barrier & sleep 4; echo "smi $(nvidia-smi -i 0 --query-gpu=utilization.gpu,power.draw --format=csv,noheader)"; wait $!; echo "timeout: $?"
echo "== halvings 5 after barrier"; $B/halvings 5
echo "== room"; for s in 1 2 3; do $B/room; done
echo "== guard"; for s in 1 2 3; do python guard.py; done
echo "== long_text"; python long_text.py 2>&1 | grep -E 'places|^torch'
echo "== long_text_right"; python long_text_right.py
