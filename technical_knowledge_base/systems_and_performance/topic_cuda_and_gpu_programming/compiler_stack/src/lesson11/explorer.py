"""Lesson 11: compiles the lesson's three kernels for the Compiler explorer's four targets and writes ../parts/32_js_cmp_0own.js (puts them in front of the explorer's list). Needs nvcc (~/kb_data/cuda/env.sh), no card."""
import json, os, re, subprocess, sys
H = os.path.dirname(os.path.realpath(__file__)); sys.path.insert(0, H + '/../../../src/compile'); sys.dont_write_bytecode = True
from parse_lib import parse_ptxas, parse_ptx, parse_sass_lines, strip_padding
B = os.path.expanduser('~/kb_data/cuda/review_work/l11/build/explorer'); os.makedirs(B, exist_ok=True); os.chdir(B)
def cut(f, name, new): s = re.search(r'__global__ void ' + name + r'\([\s\S]*?\n\}', open(f'{H}/{f}').read())[0]; return 'extern "C" ' + s.replace(f'void {name}(', f'void {new}(')
K = [('l11_square', 'square', 'square_checked.cu', 'square', 'Lesson 11: square', 'The kernel of lesson 1. Each thread reads one number, multiplies it by itself and writes the result.', 'Click line 3: the read (<code>LDG</code>), the multiplication (<code>FMUL</code>), the write (<code>STG</code>). Click line 3 again and look at the first lines: the <code>if</code> is <code>ISETP</code> and <code>@P0 EXIT</code>.'),
     ('l11_one', 'one', 'two_lines.cu', 'one', 'Lesson 11: constants with f', 'Kernel one of the puzzle: 16 steps of v = v * 0.99f + 0.01f.', 'nvcc wrote out all 16 steps: one <code>FFMA</code> (multiply and add, float32) for each.'),
     ('l11_two', 'two', 'two_lines.cu', 'two', 'Lesson 11: the same without f', 'Kernel two of the puzzle: 16 steps of v = v * 0.99 + 0.01.', 'Each step is now three instructions: <code>F2F</code> to 64 bits, <code>DFMA</code>, <code>F2F</code> back.')]
A = ['sm_80', 'sm_90a', 'sm_100a', 'sm_120']; out = []
def run(*c): return subprocess.run(c, capture_output=True, text=True, check=True)
for kid, fn, f, name, title, about, note in K:
    src = cut(f, name, fn); open(kid + '.cu', 'w').write(src + '\n'); arch = {}
    for a in A:
        c = a.replace('sm_', 'compute_'); r = run('nvcc', '-lineinfo', '-gencode', f'arch={c},code={a}', '-cubin', '-Xptxas', '-v', '-o', 'k.cubin', kid + '.cu'); res = parse_ptxas(r.stdout + r.stderr)[fn]
        run('nvcc', '-lineinfo', '-gencode', f'arch={c},code={c}', '-ptx', '-o', 'k.ptx', kid + '.cu')
        ptx = parse_ptx(open('k.ptx').read())[1][fn]; sass = strip_padding(parse_sass_lines(run('nvdisasm', '-g', '-c', 'k.cubin').stdout)[fn]); sass = sass[0] if isinstance(sass, tuple) else sass
        res = {q: res.get(q, 0) for q in ('regs', 'smem', 'spillSt', 'spillLd', 'stack', 'bars')}; arch[a] = dict(ok=True, res=res, ptx=[[t.replace('\t', '    '), sorted(set(l))] for t, l in ptx if not re.match(r'\s*\$L__(func|tmp)', t)], sass=[[t, sorted(set(l))] for t, l in sass])
    out.append(dict(id=kid, title=title, block=256, about=about, note=note, src=src.split('\n'), arch=arch)); print(kid, {a: (v['res']['regs'], len(v['sass'])) for a, v in arch.items()})
ver = re.search(r'V[\d.]+', run('nvcc', '--version').stdout)[0]
ops = {'F2F': ['Convert between two kinds of numbers with a point, here 32 and 64 bits', 'fp'], 'DFMA': ['Multiply and add with 64-bit numbers (double)', 'fp']}
open(H + '/../parts/32_js_cmp_0own.js', 'w').write('// written by src/lesson11/explorer.py (nvcc ' + ver + '); do not edit by hand\n(function(D){if(!D)return;D.kernels.unshift(...' + json.dumps(out, separators=(',', ':')) + ');const o=' + json.dumps(ops) + ';for(const k in o)if(!D.ops[k])D.ops[k]=o[k]})(window.CMP);\n')
