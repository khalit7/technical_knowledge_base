"""Lesson 20: our kernels inside the small GPT. Trained for 100 steps with our softmax, against the same model with PyTorch's; then writing with our online attention."""
import os, sys
sys.path.insert(0, os.environ['WORLD'])
import torch, torch.utils.cpp_extension as X
from kit import *
from model import GPTConfig, decode, encode, get_batch, make_model, make_optimizer, train_step

so = BUILD + '/s20_ext'; os.makedirs(so, exist_ok=True)
X.load('ours', [f'{W}/stages/operator.cu'], build_directory=so, is_python_module=False, extra_cuda_cflags=['-O3', '-arch=sm_120'],
       extra_ldflags=[f'-L{CU13}/lib', '-l:libcudart.so.13'])            # without the exact name the linker takes an older runtime: "invalid resource handle"


class CausalSoftmax(torch.autograd.Function):                              # tells autograd which operator is the way back of which
    @staticmethod
    def forward(ctx, scores, f): p = torch.ops.ours.causal_softmax(scores, f); ctx.save_for_backward(p); ctx.f = f; return p
    @staticmethod
    def backward(ctx, slope): return torch.ops.ours.causal_softmax_back(slope, ctx.saved_tensors[0], ctx.f), None


def attend(module, how):
    """the forward of the model's attention with our kernel in it; model.py itself stays as it is"""
    def forward(x):
        B, T, C = x.shape; q, k, v = (t.view(B, T, module.n_head, -1).transpose(1, 2) for t in module.qkv(x).split(C, dim=2))
        y = CausalSoftmax.apply(q @ k.transpose(-2, -1), 1 / 8) @ v if how == 'softmax' else torch.ops.ours.attention(q, k, v)
        return module.proj(y.transpose(1, 2).reshape(B, T, C))
    return forward


def with_ours(model, how):
    for b in model.blocks: b.attn.forward = attend(b.attn, how)
    return model


# one operator alone, against PyTorch: the answer and the slope
s = torch.randn(8, 4, 64, 64, device='cuda', requires_grad=True); g = torch.randn_like(s); hide = torch.ones(64, 64, dtype=torch.bool, device='cuda').triu(1)
p = CausalSoftmax.apply(s, 1 / 8); mine, = torch.autograd.grad(p, s, g)
d = s.detach().double().requires_grad_(); q = (d / 8).masked_fill(hide, float('-inf')).softmax(-1); theirs, = torch.autograd.grad(q, d, g.double())
answer('causal_softmax', p, q, 'PyTorch in 64 bit'); answer('its slope', mine, theirs, 'PyTorch in 64 bit')
try: torch.ops.ours.causal_softmax(s.detach().half(), 1 / 8)
except RuntimeError as e: print('with 16-bit scores:', str(e).splitlines()[0])

a, b = make_model(GPTConfig(attn='manual'), 'cuda'), with_ours(make_model(GPTConfig(), 'cuda'), 'softmax'); oa, ob = make_optimizer(a), make_optimizer(b)
print('step   loss with PyTorch   loss with our softmax')
for step in range(101):
    x, y = get_batch(a.cfg, step, 'cuda'); la, lb = train_step(a, oa, x, y), train_step(b, ob, x, y)
    if step in (0, 1, 10, 100): print(f'{step:4d}   {la.item():17.4f}   {lb.item():21.4f}')
answer('all parameters after 101 steps', torch.cat([v.flatten() for v in b.parameters()]), torch.cat([v.flatten() for v in a.parameters()]), "the model with PyTorch's softmax")

with torch.no_grad():
    answer('scores of the whole GPT with our online attention', with_ours(b, 'attention')(x)[0], (with_ours(b, 'softmax')(x)[0]), 'the same model with our softmax')
    with_ours(b, 'attention'); ids = encode('Alice '); start = len(ids)
    for _ in range(40):                                                    # one token at a time; the window is filled up to 64, the places after the text do not matter: causal
        w = ids[-64:]; t = torch.zeros(1, 64, dtype=torch.long, device='cuda'); t[0, :len(w)] = torch.tensor(w); ids.append(int(b(t)[0][0, len(w) - 1].argmax()))
    print('written with our attention: ' + repr(decode(ids)))
    big = torch.randn(1 << 15, 64, 64, device='cuda'); wide = hide
    report('2,097,152 rows, our operator', card_ms(lambda: torch.ops.ours.causal_softmax(big, 1 / 8)), 6.25 * big.numel(), 6 * big.numel())      # hidden scores are not read: see s13_fused.cu
    report('2,097,152 rows, PyTorch: three operators', card_ms(lambda: (big / 8).masked_fill(wide, float('-inf')).softmax(-1)), 8 * big.numel(), 6 * big.numel())
