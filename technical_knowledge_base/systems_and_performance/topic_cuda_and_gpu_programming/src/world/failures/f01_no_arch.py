"""Lessons 1 and 11: the program of lesson 1 built without -arch=sm_120. It runs to its end; only the error that somebody asks for tells."""
import os, subprocess
W, B = os.environ['WORLD'], os.environ['BUILD']
src = open(f'{W}/stages/s01_first_kernel.cu').read(); quiet = src.replace('cudaError_t e = cudaGetLastError();', 'cudaError_t e = cudaSuccess;').replace('printf("launch: %s\\n", cudaGetErrorString(e));', '').replace('printf("copy back: %s\\n", cudaGetErrorString(e));', '')
open(f'{B}/f01_quiet.cu', 'w').write(quiet)
for title, file, flag in (('nobody asks, no -arch', f'{B}/f01_quiet.cu', ''), ('the program of lesson 1, no -arch', f'{W}/stages/s01_first_kernel.cu', ''), ('the program of lesson 1, -arch=sm_120', f'{W}/stages/s01_first_kernel.cu', '-arch=sm_120')):
    b = subprocess.run(f'nvcc -w -O3 {flag} {file} -o {B}/f01', shell=True, capture_output=True, text=True); r = subprocess.run(f'{B}/f01', capture_output=True, text=True)
    print(f'== {title}: nvcc says {(b.stderr or b.stdout).strip() or "nothing"!r}, exit code of the program {r.returncode}\n{r.stdout.strip()}\n')
