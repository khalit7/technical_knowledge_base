"""Everything of lesson 15 that needs no card; writes cpu.json. usage: python -B lesson15/on_cpu.py   (CPU, 4 threads, about 1 minute)"""
import json, os, subprocess, sys
import torch, torch.nn.functional as F
import ptw
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H + '/code'); from seen import kernel
torch.set_num_threads(4); att = F.scaled_dot_product_attention; out = {'torch': torch.__version__, 'programs': {}}
for f in ('one_row', 'same_numbers', 'filled_up', 'tiles'):
    r = subprocess.run([sys.executable, '-B', f'{H}/code/{f}.py'], capture_output=True, text=True); assert r.returncode == 0, r.stderr; out['programs'][f] = {'out': r.stdout.rstrip(), 'err': ptw.scrub(r.stderr.rstrip())}
def name(call):
    try: return (kernel(call) or 'none').replace('aten::_scaled_dot_product_', '')
    except Exception as e: return 'error: ' + str(e).split('\n')[0]
N = {}
for dt in (torch.float32, torch.bfloat16, torch.float16):
    q, k, v = torch.randn(3, 2, 8, 1024, 64).to(dt); m = torch.ones(1024, 1024, dtype=torch.bool).tril(); fm = torch.zeros(1024, 1024, dtype=dt).masked_fill(~m, float('-inf'))
    N[str(dt)[6:]] = {'no mask': name(lambda: att(q, k, v)), 'is_causal': name(lambda: att(q, k, v, is_causal=True)), 'bool mask': name(lambda: att(q, k, v, attn_mask=m)), 'float mask': name(lambda: att(q, k, v, attn_mask=fm)), 'dropout': name(lambda: att(q, k, v, is_causal=True, dropout_p=.1))}
out['kernels'] = N
q, k, v = torch.randn(3, 2, 8, 64, 64); m = torch.ones(64, 64, dtype=torch.bool).tril(); fm = torch.zeros(64, 64).masked_fill(~m, float('-inf'))
out['kernels, special masks'] = {'three dimensions (1, T, T)': name(lambda: att(q, k, v, attn_mask=m[None])), 'mask of numbers that wants slopes': name(lambda: att(q, k, v, attn_mask=fm.clone().requires_grad_()))}
from torch.nn.attention import SDPBackend, sdpa_kernel
m = m.clone(); m[:, :8] = False; B = {}      # the first 8 places are filled up: rows 0 to 7 see nothing
for n, b in {'flash (CPU)': SDPBackend.FLASH_ATTENTION, 'math': SDPBackend.MATH}.items():
    with sdpa_kernel(b): y = att(q, k, v, attn_mask=m)
    B[n] = [y.isnan().sum().item(), y[:, :, :8].abs().max().item()]
B['by hand'] = [((q @ k.transpose(2, 3) / 8).masked_fill(~m, float('-inf')).softmax(-1) @ v).isnan().sum().item(), None]; out['rows that see nothing: nan, largest'] = B
# nn.MultiheadAttention: True in attn_mask means "leave out"
mha = torch.nn.MultiheadAttention(64, 1, batch_first=True); x = torch.randn(1, 6, 64); later = torch.ones(6, 6, dtype=torch.bool).triu(1); w = mha(x, x, x, attn_mask=later)[1][0]; out['MultiheadAttention, True above the diagonal: shares there'] = w[later].abs().max().item()
# what one call keeps for the way back (saved tensors, each storage once), queries, keys and values left out; float32, 2 windows, 8 heads of 64
def kept(f, *own):
    skip = {t.untyped_storage().data_ptr() for t in own}; S = {}; shapes = []
    def pack(t):
        p = t.untyped_storage().data_ptr()
        if p not in skip and p not in S: S[p] = t.untyped_storage().nbytes(); shapes.append([list(t.shape), str(t.dtype)[6:]])
        return t
    with torch.autograd.graph.saved_tensors_hooks(pack, lambda t: t): y = f()
    return {'bytes': sum(S.values()), 'shapes': shapes}
K = {}
for T in (64, 128, 256, 512, 1024, 2048):
    q, k, v = (torch.randn(2, 8, T, 64, requires_grad=True) for _ in range(3)); m = torch.ones(T, T, dtype=torch.bool).triu(1)
    K[T] = {'by hand': kept(lambda: (q @ k.transpose(2, 3) / 8).masked_fill(m, float('-inf')).softmax(-1) @ v, q, k, v), 'one call': kept(lambda: att(q, k, v, is_causal=True), q, k, v)}
out['kept'] = K
# tiles of 128 for the masks of the old page and for a causal rule
from torch.nn.attention.flex_attention import create_block_mask, flex_attention
def tiles(rule, T): b = create_block_mask(rule, None, None, T, T, device='cpu'); return [(T // 128) ** 2, b.kv_num_blocks.sum().item(), b.full_kv_num_blocks.sum().item()]
causal = lambda b, h, q, k: q >= k; near = lambda b, h, q, k: (q >= k) & (q - k < 128)
four = torch.repeat_interleave(torch.arange(4), torch.tensor([1200, 800, 1600, 496]))
out['tiles of 128, T 4096: all, mixed, full'] = {'causal': tiles(causal, 4096), 'the last 128 places': tiles(near, 4096), 'texts of 1200, 800, 1600 and 496': tiles(lambda b, h, q, k: (four[q] == four[k]) & (q >= k), 4096)}
# FlexAttention on the CPU: compiled forward runs, the way back is refused; and a block mask made for another length
q, k, v = torch.randn(3, 1, 4, 256, 64); y = att(q.double(), k.double(), v.double(), is_causal=True); bm = create_block_mask(causal, None, None, 256, 256, device='cpu'); X = {}
X['eager, largest gap to 64-bit'] = (flex_attention(q, k, v, block_mask=bm).double() - y).abs().max().item()
try: X['compiled, largest gap to 64-bit'] = (torch.compile(flex_attention)(q, k, v, block_mask=bm).double() - y).abs().max().item()
except Exception as e: X['compiled'] = 'error: ' + ptw.scrub(str(e))[:300]
for n, f in {'slopes wanted': lambda: flex_attention(q.requires_grad_(), k, v, block_mask=bm), 'another length': lambda: flex_attention(q.detach()[:, :, :200], k, v, block_mask=bm)}.items():
    try: f(); X[n] = 'ran'
    except Exception as e: X[n] = type(e).__name__ + ': ' + ptw.scrub(str(e))[:400]
from torch.nn.attention.varlen import varlen_attn
cu = torch.tensor([0, 256], dtype=torch.int32); a = q.detach()[0].transpose(0, 1).bfloat16()
try: varlen_attn(a, a, a, cu, cu, 256, 256); X['varlen'] = 'ran'
except Exception as e: X['varlen'] = type(e).__name__ + ': ' + ptw.scrub(str(e)).split('\n')[0][:300]
try: att(q, k, v, attn_mask=torch.ones(256, 256, dtype=torch.bool), is_causal=True); X['mask and is_causal'] = 'ran'
except Exception as e: X['mask and is_causal'] = type(e).__name__ + ': ' + ptw.scrub(str(e))[:300]
out['flex'] = X
# what a library hands over: GPT-2 of transformers, tiny, with an attention mask that is all ones, and with a real filled-up window
from transformers import GPT2Config, GPT2LMHeadModel
seen = []; real = torch.nn.functional.scaled_dot_product_attention
def spy(*a, **kw): seen.append({'mask': None if kw.get('attn_mask') is None else [list(kw['attn_mask'].shape), str(kw['attn_mask'].dtype)[6:]], 'is_causal': bool(kw.get('is_causal'))}); return real(*a, **kw)
torch.nn.functional.scaled_dot_product_attention = spy; net = GPT2LMHeadModel(GPT2Config(vocab_size=43, n_positions=64, n_embd=32, n_layer=1, n_head=2)).eval(); ids = torch.randint(43, (2, 16)); L = {}
for n, mk in {'no mask': None, 'mask of ones': torch.ones(2, 16, dtype=torch.long), 'second window filled up after 10': torch.tensor([[1] * 16, [1] * 10 + [0] * 6])}.items(): seen.clear(); net(ids, attention_mask=mk); L[n] = seen[-1]
torch.nn.functional.scaled_dot_product_attention = real; import transformers; out['transformers'] = {'version': transformers.__version__, 'attention': net.config._attn_implementation, **L}
json.dump(out, open(H + '/cpu.json', 'w'), indent=1); print(json.dumps(out, indent=0)[:9000])
