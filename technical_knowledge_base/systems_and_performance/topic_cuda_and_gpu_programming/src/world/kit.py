"""kit.py: what kit.h does, for the stages in Python (lessons 16, 18, 19, 20): build a library, measure with events, compare."""
import ctypes, os, re, statistics, subprocess, sys, time
import torch
W = os.path.dirname(os.path.realpath(__file__)); BUILD = os.environ.get('BUILD', os.path.expanduser('~/kb_data/cuda/world/build')); CU13 = os.environ.get('CUDA_HOME', '')
MEMORY, L2, L2_HOLDS, CALCULATIONS = (float(re.search(rf'\b{n} = ([\d.e]+)', open(W + '/kit.h').read())[1]) for n in ('MEMORY', 'L2', 'L2_HOLDS', 'CALCULATIONS'))   # one place for the limits
sys.path.insert(0, W + '/../../../topic_pytorch_ecosystem/src/model')     # the small GPT: from model import GPTConfig, make_model ...


def library(name):
    """builds stages/<name>.cu as a library and opens it. It must use the CUDA runtime that PyTorch has loaded (libcudart.so.13, by name):
    with plain -lcudart the linker takes an older one from the system, and the first launch ends in "invalid resource handle"."""
    so = f'{BUILD}/lib{name}.so'
    subprocess.run(f'nvcc -O3 -arch=sm_120 -std=c++17 --cudart=none -shared -Xcompiler -fPIC {W}/stages/{name}.cu -o {so} -L{CU13}/lib -l:libcudart.so.13 -Xlinker -rpath={CU13}/lib', shell=True, check=True)
    return ctypes.CDLL(so)


def address(t): return ctypes.c_void_p(t.data_ptr())
def stream(): return ctypes.c_void_p(torch.cuda.current_stream().cuda_stream)


def card_ms(fn, repeats=21):
    """as in kit.h: the median of 21 runs, each between two events, after 0.2 s of warming up"""
    if os.environ.get('KIT_ONCE'): fn(); torch.cuda.synchronize(); return 0
    end = time.perf_counter() + .2
    while time.perf_counter() < end: fn(); torch.cuda.synchronize()
    t = []
    for _ in range(repeats):
        a, b = torch.cuda.Event(enable_timing=True), torch.cuda.Event(enable_timing=True)
        a.record(); fn(); b.record(); b.synchronize(); t.append(a.elapsed_time(b))
    return statistics.median(t)


def report(name, ms, size, calculations):
    l2 = size < L2_HOLDS; m, c = size / (L2 if l2 else MEMORY) * 1e3, calculations / CALCULATIONS * 1e3; best = max(m, c)
    if ms > 0: print(f"time | {name:<46s} | {ms * 1e3:10.2f} µs | limit {best * 1e3:8.2f} µs ({('bytes, L2' if l2 else 'bytes') if m >= c else 'calculations'}) | {100 * best / ms:5.1f} %")


def answer(name, a, b, against): print(f'answer | {name} | largest difference {(a.double() - b.double()).abs().max().item():.3g} | against {against}')
