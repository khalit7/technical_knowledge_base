# the commands of the Atlas tab, each once, with the few lines that matter; needs run.sh's environment. $1: folder of the programs
. ~/kb_data/cuda/env.sh; B=$1; H=$(pwd); cd "$B"
say() { echo "== $*"; }
say nvcc --version; nvcc --version | sed -n 4p
say nvidia-smi compute_cap; nvidia-smi -i 0 --query-gpu=name,compute_cap,driver_version,power.limit --format=csv,noheader
say -Xptxas -v; nvcc -arch=sm_120 -Xptxas -v "$H/room.cu" -o v 2>&1 | grep -E "Function properties|registers"
say --warn-on-double-precision-use; echo '__global__ void twice(float* x) { x[threadIdx.x] *= 0.99; } int main() {}' > d.cu; nvcc -arch=sm_120 -Xptxas --warn-on-double-precision-use d.cu -o d 2>&1 | head -2
say -ptx; nvcc -arch=sm_120 -ptx "$H/batches.cu" -o b.ptx; grep -cE 'mul.f32' b.ptx
say cuobjdump -sass; cuobjdump -sass batches | grep -E 'FMUL|LDG|STG' | sed -E 's# +/\*[0-9a-fx]+\*/$##'
say cuobjdump --list-elf; cuobjdump --list-elf batches
say no -arch; nvcc "$H/batches_right.cu" -o noarch; 
cat > cards_part.sh <<'S'
echo "== run without -arch"; ./noarch
S=$KC/tools/cuda_sanitizer_api/compute-sanitizer/compute-sanitizer
for t in "--padding 64" "--tool racecheck" "--tool initcheck" "--tool synccheck"; do echo "== compute-sanitizer $t"; $S $t ./largest_right | tail -2; done
echo "== CUDA_LAUNCH_BLOCKING=1"; CUDA_LAUNCH_BLOCKING=1 ./batches_right | tail -1
S
card bash cards_part.sh 2>/dev/null
say ncu --query-metrics; "$KC/tools/nsight_compute/ncu" --query-metrics --chips gb202 2>/dev/null | grep -cE '^[a-z0-9]+__'
say ncu --version; "$KC/tools/nsight_compute/ncu" --version | tail -1
