#!/usr/bin/env python3
"""Python reference for every derived number in the Reading tab of Topic: hardware.

Run from anywhere with a plain python3 (stdlib only):
    python3 src/read/recompute.py
Writes src/read/out/expected.json and src/parts/22_js_rd_data.js (the page's data, generated, do not edit).
Inputs: src/read/inputs/llama31_8b_config.json (Hugging Face config, unsloth mirror of the gated Meta repo),
src/world/numbers.json (the course's bench measurements: two RTX 5090s and a Ryzen 9 9950X; replaced the
Apple M1 Pro measurements on 2026-12-18), and vendor figures typed below with their URLs (fetched 2026-10-05,
Rubin's revised bandwidth 2026-12-18). Since 2026-12-18 this data serves the Advanced tab (the old Reading tab).
"""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.dirname(HERE)
cfg = json.load(open(os.path.join(HERE, 'inputs', 'llama31_8b_config.json')))
W = json.load(open(os.path.join(SRC, 'world', 'numbers.json')))

# ---------- 1. The running example: Llama 3.1 8B, one training step ----------
d, L, V = cfg['hidden_size'], cfg['num_hidden_layers'], cfg['vocab_size']
nh, nkv, hd, ff = cfg['num_attention_heads'], cfg['num_key_value_heads'], cfg['head_dim'], cfg['intermediate_size']
attn = d * nh * hd + 2 * d * nkv * hd + nh * hd * d          # q, k, v, o
mlp = 3 * d * ff                                              # gate, up, down
norms = 2 * d
per_layer = attn + mlp + norms
embed = V * d
head = V * d                                                  # untied (tie_word_embeddings false)
N = L * per_layer + embed + head + d                          # + final norm
N_matmul = L * (attn + mlp) + head                            # weights that take part in a matmul
SEQ, SEQS = 8192, 64
TOK = SEQ * SEQS                                              # tokens in one step (illustrative choice)
flops_6nd = 6 * N * TOK
flops_matmul = 6 * N_matmul * TOK
attn_flops_tok = 6 * 2 * L * SEQ * d * 0.5                    # QK^T and AV, forward+backward, causal half
flops_full = flops_matmul + attn_flops_tok * TOK
bytes_bf16 = 2 * N
states_bytes = 16 * N                                         # bf16 w + bf16 g + fp32 master + Adam m, v

H100 = dict(bf16=989.5e12, bw=3.35e12, mem=80e9, nvlink_dir=450e9, sms=132)
mfu = 0.40
step_1gpu = flops_6nd / (H100['bf16'] * mfu)

# ---------- 2. CPU core vs GPU SM: one 64 x 64 x 64 matmul tile ----------
TILE = 64
tile_fma = TILE ** 3
cpu1 = W['cpu']['fp32_1_thread_2048']                    # one Ryzen 9 9950X core, numpy fp32 matmul, measured
mm32 = W['matmul']['fp32']['8192']                         # RTX 5090 fp32 matmul (CUDA cores), measured
SMS = W['bench']['sm_count']
units = [
    # name, FMA per cycle (spec), clock GHz, measured GFLOP/s per unit or None, source key
    dict(id='cpu', name='Ryzen 9 9950X, one core (the bench)', fma=32, ghz=cpu1['core_mhz'] / 1e3, meas=cpu1['value'],
         src='bench', how='two 512-bit FMA pipes x 16 fp32 lanes (AVX-512); clock and rate measured on the bench (world/runs/cpu.json)'),
    dict(id='sm', name='RTX 5090, one SM, CUDA cores (the bench)', fma=128, ghz=mm32['sm_mhz'] / 1e3, meas=mm32['value'] * 1e3 / SMS,
         src='bench', how='128 fp32 lanes per SM; measured = whole-GPU fp32 matmul / 170 SMs, at the clock it ran (world/runs/matmul.json)'),
    dict(id='h100c', name='H100 SXM, one SM, CUDA cores (fp32)', fma=128, ghz=None, meas=None,
         src='hopper', how='128 FP32 CUDA cores per SM'),
    dict(id='h100t', name='H100 SXM, one SM, tensor cores (BF16, dense)', fma=2048, ghz=None, meas=None,
         src='a100wp', how='A100 SM: 1,024 dense FP16 FMA per clock; Hopper SM: 2x the A100 SM rate'),
]
h100_clock = H100['bf16'] / (H100['sms'] * 2048 * 2) / 1e9     # implied by the 989.5 TFLOPS dense figure
for u in units:
    if u['ghz'] is None:
        u['ghz'] = round(h100_clock, 3)
    u['cycles'] = tile_fma / u['fma']
    u['ns'] = u['cycles'] / u['ghz']
    u['gflops_spec'] = 2 * u['fma'] * u['ghz']
    if u['meas']:
        u['fma_meas'] = u['meas'] / 2 / u['ghz']

# ---------- 3. Memory: one decode token of the 8B in bf16 ----------
w_bytes = bytes_bf16
mem = [
    dict(id='m1', name='Apple M1 Pro, LPDDR5 (published)', kind='LPDDR5', bw=200e9, cap=16e9),
    dict(id='r5090m', name='RTX 5090, GDDR7 (measured read, the bench)', kind='GDDR7', bw=W['memory']['dram_read_gbps']['value'] * 1e9, cap=32e9, meas=True),
    dict(id='r5090', name='RTX 5090, GDDR7', kind='GDDR7', bw=1792e9, cap=32e9),
    dict(id='h100', name='H100 SXM, HBM3', kind='HBM3', bw=3.35e12, cap=80e9),
    dict(id='b200', name='B200, HBM3e', kind='HBM3e', bw=8e12, cap=180e9),
    dict(id='lpx', name='Groq 3 LPX rack, SRAM only (announced)', kind='SRAM', bw=40e15, cap=128e9, claim_tps=1000),
]
for m in mem:
    m['ms'] = w_bytes / m['bw'] * 1e3
    m['tps'] = 1e3 / m['ms']
    m['fits'] = w_bytes <= m['cap']
# full-memory reads per second (a model that fills memory decodes at most this many tokens/s at batch 1)
reads = [('RTX 5090 (measured, the bench)', mem[1]['bw'], 32e9), ('RTX 5090', 1792e9, 32e9), ('H100 SXM', 3.35e12, 80e9),
         ('H200', 4.8e12, 141e9), ('B200 (HGX)', 8e12, 180e9), ('MI300X', 5.3e12, 192e9), ('MI355X', 8e12, 288e9),
         ('TPU v6e', 1638e9, 32e9), ('TPU7x Ironwood', 7380e9, 192 * 2**30)]
reads = [dict(name=n, bw=b, cap=c, per_s=b / c) for n, b, c in reads]
rf = W['roofline']['tensor_bf16']                 # one bf16 8192 x 8192 linear layer on the bench, 1 and 128 input rows
lin_b1, lin_b128 = rf['rows1'], rf['rows128']

# ---------- 4. Ridge points (dense, FLOP per byte) ----------
ridge = [('A100 SXM 80GB', 'BF16', 312e12, 2039e9), ('H100 SXM', 'BF16', 989.5e12, 3.35e12),
         ('B200 (HGX)', 'BF16', 2250e12, 8e12), ('B200 (HGX)', 'FP8', 4500e12, 8e12), ('B200 (HGX)', 'FP4', 9000e12, 8e12), ('Rubin (announced; 19.2 TB/s as revised)', 'BF16', 4000e12, 19.2e12),
         ('RTX 5090', 'BF16, FP32 accumulate', 209.5e12, 1792e9), ('MI355X', 'BF16', 2516.6e12, 8e12),
         ('TPU7x Ironwood', 'BF16', 2307e12, 7380e9),
         ('RTX 5090 (measured, the bench)', 'BF16', W['matmul']['bf16']['8192']['value'] * 1e12, mem[1]['bw'])]
ridge = [dict(name=n, fmt=f, peak=p, bw=b, ridge=p / b) for n, f, p, b in ridge]

# MFU check (Llama 3 405B, Table 4 row 2): 400 TFLOP/s per GPU against 989.5 dense
mfu_llama = 400e12 / 989.5e12

# ---------- 6. All-reduce of the 8B's bf16 gradients ----------
G = 8
S = bytes_bf16
ring_factor = 2 * (G - 1) / G
links = dict(nvlink=450e9, ib=50e9, pcie=63e9)    # per GPU per direction: NVLink 4 (900 GB/s total), IB NDR 400 Gb/s, PCIe 5.0 x16 (32 GT/s x 16, 128b/130b, as the interconnects page)
ar = {k: ring_factor * S / v for k, v in links.items()}
ar_pcie_2gpu = 2 * (2 - 1) / 2 * S / links['pcie']
# the bench measured: NCCL all-reduce bus bandwidth between its two GPUs (P2P disabled, through host memory)
ar_bench_gbps = W['nccl']['all_reduce']['busbw_plateau_gbps']['value'] * 1e9
ar_bench_2gpu = 2 * (2 - 1) / 2 * S / ar_bench_gbps
step_8gpu = flops_6nd / (8 * H100['bf16'] * mfu)
# tensor parallel (TP = 8) traffic for one 8,192-token sequence: 2 all-reduces forward + 2 backward per layer
act = SEQ * d * 2
tp_n = 4 * L
tp_bytes = tp_n * ring_factor * act
tp_time = {k: tp_bytes / links[k] for k in ('nvlink', 'ib')}
tp_compute = 6 * N * SEQ / (8 * H100['bf16'] * mfu)

# ---------- 7. Scale ladder for B200-class parts (dense BF16) ----------
dgx_kw = 14.3
pue = 1.2                                          # assumption, labelled on the page
gpus_per_gw = 1e9 / (dgx_kw * 1e3 / 8 * pue)
ladder = dict(chip_pf=2.25, node_pf=18, rack_pf=180, rack_gpus=72, gw_gpus=gpus_per_gw, gw_ef=gpus_per_gw * 2.25e15 / 1e18)

# ---------- 9. Peak per dollar-hour (on-demand list prices: Lambda read 2026-12-19, was 2.79 / 3.99 / 6.69 on 2026-10-05; Google Cloud TPU fetched 2026-10-05) ----------
price = [('A100 SXM', 312, 2.039, 3.19, 'Lambda'), ('H100 SXM', 989.5, 3.35, 4.59, 'Lambda'), ('B200 SXM', 2250, 8.0, 7.69, 'Lambda'),
         ('TPU v5e', 197, 0.859, 1.20, 'Google Cloud'), ('TPU v6e', 918, 1.638, 2.70, 'Google Cloud'), ('TPU7x Ironwood', 2307, 7.38, 12.00, 'Google Cloud')]
price = [dict(name=n, tf=t, tbs=b, usd=u, who=w, tf_per_usd=t / u, tbs_per_usd=b / u) for n, t, b, u, w in price]
gpu_h_8b = 1.46e6
card_flops = 6 * N * 15e12
implied_mfu_card = card_flops / (gpu_h_8b * 3600 * H100['bf16'])
cost_8b_list = gpu_h_8b * 4.59

FT_TOK = 1e9
ft_flops = 6 * N_matmul * FT_TOK   # multiplied weights only: the input table is looked up (corrected 2026-12-19; was 6 * N, 4.2 hours)
ft = {}
for nm, pk, usd in (('H100 SXM', 989.5e12, 4.59), ('B200 SXM', 2250e12, 7.69)):
    sec = ft_flops / (8 * pk * mfu)
    ft[nm] = dict(sec=sec, hours=sec / 3600, usd=8 * sec / 3600 * usd, price=usd)
out = dict(ft=dict(tokens=FT_TOK, flops=ft_flops, runs=ft),
    model=dict(N=N, N_matmul=N_matmul, embed=embed, per_layer=per_layer, d=d, L=L, V=V, nkv=nkv, ff=ff),
    step=dict(tokens=TOK, seq=SEQ, seqs=SEQS, flops_6nd=flops_6nd, flops_matmul=flops_matmul, flops_full=flops_full,
              attn_share=attn_flops_tok * TOK / flops_matmul, bytes_bf16=bytes_bf16, states=states_bytes,
              step_1gpu=step_1gpu, step_8gpu=step_8gpu, step_64gpu=flops_6nd / (64 * H100['bf16'] * mfu), mfu=mfu),
    tile=dict(n=TILE, fma=tile_fma, units=units, h100_clock=h100_clock),
    mem=mem, reads=reads,
    bench_linear=dict(b1_us=lin_b1['us'], b1_gbs=lin_b1['gbps'], b1_mhz=lin_b1['sm_mhz'], b128_us=lin_b128['us'], b128_tf=lin_b128['value'], b128_mhz=lin_b128['sm_mhz'], b128_w=lin_b128['power_w']),
    ridge=ridge, mfu_llama=mfu_llama,
    ar=dict(pcie_2gpu=ar_pcie_2gpu, bench_2gpu=ar_bench_2gpu, bench_gbps=ar_bench_gbps, G=G, S=S, ring_factor=ring_factor, links=links, t=ar, tp_bytes=tp_bytes, tp_time=tp_time, tp_compute=tp_compute, act=act, tp_n=tp_n),
    ladder=ladder, pue=pue, dgx_kw=dgx_kw,
    price=price, card=dict(gpu_h=gpu_h_8b, flops=card_flops, implied_mfu=implied_mfu_card, cost=cost_8b_list),
    bench=dict(gpu_fp32=mm32['value'], gpu_fp32_mhz=mm32['sm_mhz'], read=mem[1]['bw'] / 1e9, cpu_core=cpu1['value'], cpu_core_mhz=cpu1['core_mhz'],
               cpu_8=W['cpu']['fp32_8_threads_2048']['value'], sms=SMS),
)
os.makedirs(os.path.join(HERE, 'out'), exist_ok=True)
json.dump(out, open(os.path.join(HERE, 'out', 'expected.json'), 'w'), indent=1)
with open(os.path.join(SRC, 'parts', '22_js_rd_data.js'), 'w') as f:
    f.write('// ---- Reading tab data: generated by src/read/recompute.py, do not edit ----\n')
    f.write('window.RDH=' + json.dumps(out, separators=(',', ':')) + ';\n')

def p(*a): print(*a)
p('N', N, 'N_matmul', N_matmul, 'embed', embed)
p('step tokens', TOK, '6ND %.3e' % flops_6nd, 'matmul-only %.3e' % flops_matmul, 'attn share %.3f' % out['step']['attn_share'])
p('states GB %.1f bf16 GB %.2f' % (states_bytes / 1e9, bytes_bf16 / 1e9))
p('step 1 gpu %.1f s, 8 gpu %.1f s, 64 gpu %.2f s' % (step_1gpu, step_8gpu, out['step']['step_64gpu']))
for u in units: p(u['id'], 'cycles', u['cycles'], 'ns %.0f' % u['ns'], 'GF spec %.1f' % u['gflops_spec'], 'meas', u.get('meas'), u.get('fma_meas'))
p('h100 clock %.4f' % h100_clock)
for m in mem: p(m['id'], 'ms %.4f' % m['ms'], 'tps %.1f' % m['tps'], m['fits'])
for r in reads: p(r['name'], '%.1f' % r['per_s'])
p('bench linear', out['bench_linear'])
for r in ridge: p(r['name'], r['fmt'], '%.1f' % r['ridge'])
p('mfu llama %.4f' % mfu_llama)
p('allreduce', {k: round(v * 1e3, 1) for k, v in ar.items()}, 'ms')
p('tp bytes GB %.2f' % (tp_bytes / 1e9), {k: round(v * 1e3, 1) for k, v in tp_time.items()}, 'ms; compute %.1f ms' % (tp_compute * 1e3))
p('ladder', ladder)
for r in price: p(r['name'], '%.0f TF/$h' % r['tf_per_usd'], '%.2f TB/s per $h' % r['tbs_per_usd'])
p('card', out['card'])
p('ft', out['ft'])
