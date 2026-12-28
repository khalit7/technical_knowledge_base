"""The page's own kernels, cut out of its programs, so that what is measured is what the page prints. (Triton reads a kernel's text from its file, so the cut kernels are written to one.)"""
import importlib.util, os, re
import triton, triton.language as tl
H = os.path.dirname(os.path.realpath(__file__)); B = os.environ.get('BUILD', '/tmp'); TEXT = {}
for n in ('ten_numbers', 'square', 'softmax', 'matmul', 'turns'):
    for t in re.findall(r'^@triton\.jit\ndef [\s\S]*?(?=\n\n|\Z)', open(f'{H}/{n}.py').read(), re.M): TEXT[re.search(r'def (\w+)', t)[1]] = t.rstrip()
TEXT['nothing'] = '@triton.jit\ndef nothing(x, n):\n    if tl.program_id(0) >= n: tl.store(x, 1.0)'
open(f'{B}/cut18.py', 'w').write('import triton\nimport triton.language as tl\n\n' + '\n\n'.join(TEXT.values()) + '\n')
s = importlib.util.spec_from_file_location('cut18', f'{B}/cut18.py'); m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
globals().update({k: getattr(m, k) for k in TEXT})
