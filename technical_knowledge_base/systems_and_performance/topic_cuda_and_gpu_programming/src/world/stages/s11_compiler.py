# where: host
"""Lesson 11: the square kernel on its way down: PTX (the text that names no chip's instructions) and SASS (what the RTX 5090 runs). Needs no card."""
import os, re, subprocess
W, B = os.environ['WORLD'], os.environ['BUILD']
src = f'{W}/stages/s01_first_kernel.cu'
sh = lambda c: subprocess.run(c, shell=True, capture_output=True, text=True, check=True).stdout
ptx = sh(f'nvcc -O3 -arch=sm_120 -ptx {src} -o -')
print('nvcc -O3 -arch=sm_120 -ptx s01_first_kernel.cu -o -\n'); print(ptx[ptx.index('.version'):].strip())
sh(f'nvcc -O3 -arch=sm_120 {src} -o {B}/s11')
sass = [re.sub(r'\s*/\* 0x[0-9a-f]+ \*/', '', l).strip() for l in sh(f'cuobjdump -sass {B}/s11').splitlines()]
sass = [l for l in sass if re.match(r'/\*[0-9a-f]{4}\*/', l)]
print('\ncuobjdump -sass s01_first_kernel      (addresses in front; the bytes of the instructions are cut)\n'); print('\n'.join(sass))
work = [l for l in sass if not re.search(r'\bNOP\b|BRA', l)]
print(f'\n{len(work)} instructions without the filling at the end (NOP) and the closing BRA')
print('\ncuobjdump --list-elf s01_first_kernel\n' + sh(f'cuobjdump --list-elf {B}/s11 | sed "s/.*: //"').strip())
