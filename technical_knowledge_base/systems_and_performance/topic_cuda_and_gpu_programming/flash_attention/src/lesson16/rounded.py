"""Section 6: our results, rounded to bfloat16 as PyTorch's are, against 64 bits. usage: python rounded.py <build folder>"""
import os, sys; B = sys.argv[1]; sys.argv = ['measure.py', B, 'once', 'nothing']   # takes the data and the 64-bit results of measure.py, launches none of its kernels
exec(open(os.path.dirname(os.path.realpath(__file__)) + '/measure.py').read())
q, k, v = data(4096); w = right(q, k, v, 4096); o = torch.empty(32, 4096, 64, device='cuda'); good(ours.go(0, ptr(q), ptr(k), ptr(v), ptr(o), 32, 4096, None, st)); torch.cuda.synchronize()
big = lambda x: f'{(x.double() - w).abs().max().item():.4f}'
print('largest difference from 64 bits: our result', big(o), '| rounded to bfloat16', big(o.bfloat16()), '| the 64-bit result rounded to bfloat16', big(w.bfloat16()))
