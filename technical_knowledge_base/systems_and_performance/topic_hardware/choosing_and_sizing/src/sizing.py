"""Hardware: choosing and sizing (lesson 13): every number the Reading tab computes, and its data part.

Reads the Chip atlas data (chips/chips.json, written by chips/chips_data.py) and the course world (../../src/world/numbers.json);
writes parts/22_js_cs_data.js (window.CSD) and out/expected.json. The page's JavaScript (23_js_cs.js) repeats the sizing
formulas; check_numbers.mjs compares the two and finds the prose numbers in the built page. CPU only, standard library.
Run: python3 sizing.py
"""
import json, math, os

HERE = os.path.dirname(os.path.abspath(__file__))
CH = {c['id']: c for c in json.load(open(os.path.join(HERE, 'chips', 'chips.json')))['chips']}
W = json.load(open(os.path.join(HERE, '..', '..', 'src', 'world', 'numbers.json')))


def rh(x):   # round half up, as the atlas's JavaScript (Math.round): 312.5 -> 313
    return int(math.floor(x + 0.5))


def r(x, n=4):
    return float(f"{x:.{n}g}")


# ---------------------------------------------------------------- the bench, from the world (measured on GPU 0, 2026-12-18)
BENCH = dict(bf16_meas=220.7, dram_meas=1684.0, clock_mhz=2647, ridge_meas=131,
             tok_graph_ms=2.40, tok_floor_ms=0.59, tok_eager_ms=5.77, kernels=1205,   # batch 1 (eager: 1,205 x 4.66 us = 5.61 ms of issuing + 0.15 ms, lesson 4)
             kernels_b64=W['token_qwen0_5b']['decode']['64']['kernel_ms']['kernels'])  # 1,301 at batch 64

# ---------------------------------------------------------------- (a) every chip on the same axes
ROWS = [  # id, label, what the vendor prints for the scale-up link
    ('rtx5090', 'RTX 5090 (the bench)'), ('h100', 'H100 SXM'), ('h200', 'H200 SXM'), ('b200', 'B200 (HGX B200)'),
    ('gb200', 'GB200 NVL72, per GPU'), ('b300', 'B300 (HGX B300)'), ('rubin', 'Rubin (Vera Rubin NVL72), per GPU'),
    ('mi300x', 'MI300X'), ('mi355x', 'MI355X'), ('tpuv5p', 'TPU v5p'), ('tpu7x', 'TPU7x (Ironwood)'),
    ('trn2', 'Trainium2'), ('gaudi3', 'Gaudi 3')]
atlas = []
for cid, label in ROWS:
    c = CH[cid]
    pk = c['peaks']
    price = [p for p in c.get('price', []) if p['unit'] in ('GPU-hour', 'chip-hour')]
    price = price[-1] if price else None
    atlas.append(dict(id=cid, name=label, bf16=pk.get('bf16'), fp8=pk.get('fp8'), fp4=pk.get('fp4'),
                      mem=c['mem'], bw=c['bw'], ridge=rh(pk['bf16'] / c['bw']) if pk.get('bf16') and c['bw'] else None,
                      ridge8=rh(pk['fp8'] / c['bw']) if pk.get('fp8') and c['bw'] else None,
                      tdptxt=c.get('tdptxt'),
                      dom=c['dom'][1], domname=c['dom'][0], link=c.get('link'), linkname=c.get('linkname'),
                      tdp=c.get('tdp'), price=price and dict(usd=price['usd'], unit=price['unit'], date=price['date'], what=price['what']),
                      status=c['status']))

# ---------------------------------------------------------------- (b) the three demands per workload: Llama 3.1 8B on one H100 SXM
# Multiplied weights N = 7,504,924,672 (the 0.525 B input table is looked up, not multiplied; lesson 6);
# weight bytes in bf16 = 8,030,261,248 x 2 (all weights stored; a decode step reads every multiplied weight and one table row per sequence).
N_MUL, P_ALL, L, H = 7504924672, 8030261248, 32, 4096
KV_TOK = 131072                          # 2 x 32 layers x 8 KV heads x 128 x 2 bytes (config.json)
WB = N_MUL * 2                           # bytes of multiplied weights read per step
H100 = dict(peak=989.5e12, bw=3.35e12)


def attn_fwd(ctx):                       # lesson 6: 4 x positions x width x layers per token, forward
    return 4 * ctx * H * L


def decode(batch, ctx):
    fl = batch * (2 * N_MUL + attn_fwd(ctx))
    by = WB + batch * ctx * KV_TOK
    return fl, by


def prefill(prompts, plen):
    toks = prompts * plen
    fl = toks * 2 * N_MUL + prompts * attn_fwd(plen) * plen / 2   # causal: on average plen/2 positions per token
    by = WB + toks * KV_TOK                                          # weights once, the new cache written once
    return fl, by


def train(tokens, seqlen):
    # one micro-batch, forward and backward: 6N per token plus attention by its causal half, backward twice forward (lesson 6)
    fl = tokens * (6 * N_MUL + 3 * attn_fwd(seqlen) / 2)
    # weight traffic only, a stated model: bf16 weights read three times (forward, backward for the activations' gradients,
    # backward for the weights' gradients) and bf16 gradients written once: 8 bytes per multiplied weight.
    # Activations are left out (they add traffic, so the true intensity is lower); the optimizer runs once per step, not per micro-batch.
    by = 8 * N_MUL
    return fl, by


WORK = [
    ('dec1', 'Decode, batch 1, 1,024-token context', decode(1, 1024)),
    ('dec64', 'Decode, batch 64, 1,024-token context', decode(64, 1024)),
    ('dec512', 'Decode, batch 512, 128-token context', decode(512, 128)),
    ('declong', 'Decode, batch 8, 32,768-token context', decode(8, 32768)),
    ('pre', 'Prefill, 8 prompts of 2,048 tokens', prefill(8, 2048)),
    ('train', 'Training, one micro-batch of a 4,096-token sequence', train(4096, 4096)),
]
work = []
for k, name, (fl, by) in WORK:
    tc, tm = fl / H100['peak'], by / H100['bw']
    work.append(dict(id=k, name=name, gflop=r(fl / 1e9), gb=r(by / 1e9), ai=r(fl / by, 3), t_cmp_ms=r(tc * 1e3, 3), t_mem_ms=r(tm * 1e3, 3),
                     binds='compute' if tc > tm else 'memory', ratio=r(max(tc, tm) / min(tc, tm), 3)))
ridges = dict(bench_meas=131, bench_ds=round(209.5e12 / 1.792e12), h100=round(989.5 / 3.35), b200=round(2250 / 8.0),
              rubin=round(4000 / 19.2), mi355x=round(2516.6 / 8.0), tpu7x=round(2307 / 7.38), h100_fp8=round(1979 / 3.35))

# ---------------------------------------------------------------- (c) sizing: lesson 6's formulas and lesson 12's failure model
RATE = 419 / (54 * 2048) * 1000          # Llama 3: 419 unexpected interruptions in 54 days on 2,048 servers, per 1,000 server-days
CKPT = dict(C=5.0, D=10.0, R=5.0)        # minutes, lesson 12's illustrative inputs: C is the checkpoint write Kokolis et al. assume; D and R chosen inside their 5 to 20 min of restart


def mtbf_min(gpus, rate=RATE, per_server=8):
    return 24 * 60 / (gpus / per_server * rate / 1000)


def eff_exact(T, mu, C, D, R):
    if T <= C:
        return 0.0
    return (T - C) / ((mu + D) * math.exp(R / mu) * math.expm1(T / mu))


def t_young(mu, C):
    return math.sqrt(2 * mu * C) + C


def t_opt(mu, C, D, R):
    lo, hi = math.log(C * 1.0001 + 1e-9), math.log(max(50 * mu, 10 * C))
    g = (math.sqrt(5) - 1) / 2
    f = lambda x: -eff_exact(math.exp(x), mu, C, D, R)
    a, b = lo, hi
    c, d = b - g * (b - a), a + g * (b - a)
    for _ in range(200):
        if f(c) < f(d):
            b = d
        else:
            a = c
        c, d = b - g * (b - a), a + g * (b - a)
    return math.exp((a + b) / 2)


def goodput(gpus, C=CKPT['C'], D=CKPT['D'], R=CKPT['R']):
    if gpus <= 8:   # one server: failures are rare against any run; the model still applies
        pass
    mu = mtbf_min(gpus)
    T = t_opt(mu, C, D, R)
    return dict(mtbf_min=mu, T_min=T, T_young_min=t_young(mu, C), good=eff_exact(T, mu, C, D, R),
                good_young=eff_exact(t_young(mu, C), mu, C, D, R))


def size_train(N, D, peak_tf, mfu, gpus, price, attn=0.0, fail=True, C=None):
    C = C or 6 * N * D * (1 + attn)
    gpuh = C / (peak_tf * 1e12 * mfu) / 3600
    g = goodput(gpus)['good'] if fail else 1.0
    days = gpuh / gpus / 24 / g
    return dict(C=C, gpuh=gpuh, good=g, days=days, cost=gpuh * price / g if price else None, cost_nofail=gpuh * price if price else None)


PRESETS = {
    'guest_bench': dict(lab="Qwen2.5-0.5B's 18 trillion tokens on RTX 5090s at the bench's measured MFU", N=494032768, D=18e12,
                        chip='rtx5090', mfu=0.531, gpus=185, attn=0.0),
    'guest_h100': dict(lab='The same run on H100 SXMs at an assumed 40% MFU', N=494032768, D=18e12, chip='h100', mfu=0.40, gpus=52, attn=0.0),
    'guest_b200': dict(lab='The same run on B200s at an assumed 40% MFU', N=494032768, D=18e12, chip='b200', mfu=0.40, gpus=23, attn=0.0),
    'ft_h100': dict(lab='Fine-tune Llama 3.1 8B on 1 billion tokens, 8 H100 SXMs at an assumed 40% MFU', N=7504924672, D=1e9, chip='h100', mfu=0.40,
                    gpus=8, attn=0.0),
    'ft_b200': dict(lab='The same fine-tune on 8 B200s at an assumed 40% MFU', N=7504924672, D=1e9, chip='b200', mfu=0.40, gpus=8, attn=0.0),
    'llama405': dict(lab='Llama 3 405B: its published 3.8e25 FLOPs on 16,384 H100s at 400 TFLOP/s each', N=403752042496, D=15.6e12,
                     chip='h100', mfu=400 / 989.5, gpus=16384, attn=0.0, C=3.8e25),
}
PRICE = {'rtx5090': 1.39, 'h100': 4.59, 'b200': 7.69}
PEAK = {'rtx5090': 209.5, 'h100': 989.5, 'b200': 2250.0}
sized = {k: {kk: (r(v, 6) if isinstance(v, float) else v) for kk, v in size_train(p['N'], p['D'], PEAK[p['chip']], p['mfu'], p['gpus'], PRICE[p['chip']], p['attn'], C=p.get('C')).items()}
         for k, p in PRESETS.items()}
gp = {g: {k: r(v, 5) for k, v in goodput(g).items()} for g in (8, 185, 2048, 16384, 131072)}
# Llama 3 405B at Meta's published "higher than 90% effective training time" instead of the model's goodput (upper bounds: > 90% kept)
_l = PRESETS['llama405']
_g0 = size_train(_l['N'], _l['D'], PEAK['h100'], _l['mfu'], _l['gpus'], PRICE['h100'], 0.0, fail=False, C=_l['C'])
l405_meta90 = dict(good=0.90, gpuh_billed=r(_g0['gpuh'] / 0.90, 6), days=r(_g0['gpuh'] / _l['gpus'] / 24 / 0.90, 6),
                   cost=r(_g0['gpuh'] * PRICE['h100'] / 0.90, 6), gpuh_model=r(_g0['gpuh'] / goodput(_l['gpus'])['good'], 6), card_gpuh=30.84e6)


def size_serve(load_tps, tps_per_gpu, price):
    gpus = math.ceil(load_tps / tps_per_gpu)
    return dict(gpus=gpus, usd_per_m=price / (tps_per_gpu * 3600) * 1e6)


SERVE = {  # measured (lesson 6, the bench, graphed decode) or a bandwidth ceiling at a stated MBU
    'guest_b1': dict(lab='0.5B guest, batch 1, the bench (measured, 416 tokens/s)', tps=416, price=1.39),
    'guest_b64': dict(lab='0.5B guest, batch 64, the bench (measured, 22,670 tokens/s)', tps=22670, price=1.39),
    'seven_b64': dict(lab='7B guest, batch 64, the bench (measured, 3,665 tokens/s)', tps=3665, price=1.39),
}
serve = {k: {kk: r(v, 5) for kk, v in size_serve(1e6, s['tps'], s['price']).items()} for k, s in SERVE.items()}


def serve_ceiling(bw_gbs, w_gb, kv_mb, batch, mbu, load, price, mem_gb):
    """Decode at a bandwidth ceiling (lesson 6): step = (weights + batch x KV per sequence) / (bandwidth x MBU)."""
    by = w_gb * 1e9 + batch * kv_mb * 1e6
    step = by / (bw_gbs * 1e9 * mbu)
    tps = batch / step
    gpus = math.ceil(load / tps)
    return dict(step_ms=step * 1e3, tps=tps, gpus=gpus, usd_per_m=price / (tps * 3600) * 1e6, need_gb=by / 1e9, fits=by / 1e9 <= mem_gb)


# the measured MBU at batch 64 (lesson 6), from the world: the step's bytes over its graphed step time, against the measured 1,684 GB/s
# (lesson 6 quotes it against the datasheet's 1,792: 22.0%; the same step is 23.4% of 1,684)
_T64 = W['token_qwen0_5b']['decode']['64']
BYTES64 = 0.988065536e9 + 64 * 1.96608e6
MBU64 = r(BYTES64 / (_T64['graph_ms']['value'] / 1e3) / 1684e9, 4)
MBU64_DS = r(BYTES64 / (_T64['graph_ms']['value'] / 1e3) / 1792e9, 4)
SPRE = {  # serving presets: bandwidth GB/s, weights GB, KV MB per sequence, batch, MBU, load tokens/s, price, memory GB
    'guest64': dict(lab='0.5B guest, batch 64, the bench, at its bandwidth ceiling', bw=1684, w=0.988065536, kv=1.96608, batch=64, mbu=1.0,
                    load=1e6, price=1.39, mem=34.36),
    'guest64m': dict(lab='The same at the measured MBU (23.4% of the measured 1,684 GB/s)', bw=1684, w=0.988065536, kv=1.96608, batch=64, mbu=MBU64, load=1e6, price=1.39, mem=34.36),
    'l8h100': dict(lab='Llama 3.1 8B, batch 1, 4,096-token context, one H100 SXM, at its bandwidth ceiling', bw=3350, w=15.009849344, kv=536.870912,
                   batch=1, mbu=1.0, load=1e5, price=4.59, mem=80),
    'l8h100b': dict(lab='The same at batch 32', bw=3350, w=15.009849344, kv=536.870912, batch=32, mbu=1.0, load=1e5, price=4.59, mem=80),
}
served_c = {k: {kk: (r(v, 5) if isinstance(v, float) else v) for kk, v in serve_ceiling(p['bw'], p['w'], p['kv'], p['batch'], p['mbu'], p['load'], p['price'], p['mem']).items()}
            for k, p in SPRE.items()}
chips405 = {cid: math.ceil(405.853388800 * 2 / CH[cid]['mem']) for cid in ('h100', 'b300', 'mi355x', 'rtx5090')}
chips405_b300max = math.ceil(405.853388800 * 2 / 288)   # at the Blackwell Ultra maximum (GB300's blog figure), not the HGX B300's 2.1 TB / 8

# ---------------------------------------------------------------- (d) GB200 against H100: the headline normalised step by step
gb, h = CH['gb200'], CH['h100']
peel = [
    dict(step='As printed: the rack against one GPU', a=1440000, b=3958, note='GB200 NVL72: 1,440 PFLOP/s NVFP4 with sparsity, 72 GPUs; H100 SXM: 3,958 TFLOP/s FP8 with sparsity'),
    dict(step='Per GPU', a=1440000 / 72, b=3958, note='divide the rack by its 72 GPUs'),
    dict(step='Dense', a=gb['peaks']['fp4'], b=h['peaks']['fp8'], note='halve both: 2:4 sparsity doubles a printed rate'),
    dict(step='Same format (FP8 dense)', a=gb['peaks']['fp8'], b=h['peaks']['fp8'], note='the H100 has no FP4; FP8 on both (BF16 gives the same ratio)'),
    dict(step='Per die', a=gb['peaks']['fp8'] / 2, b=h['peaks']['fp8'], note='a Blackwell GPU is two dies in one package (lesson 11)'),
]
for p in peel:
    p['ratio'] = r(p['a'] / p['b'], 4)
per_w_chip = (gb['peaks']['bf16'] / 1200) / (h['peaks']['bf16'] / 700)
per_w_sys = (gb['peaks']['bf16'] / 1667) / (h['peaks']['bf16'] / 1275)
per_usd_b200 = (CH['b200']['peaks']['bf16'] / 7.69) / (h['peaks']['bf16'] / 4.59)
norm = dict(peel=peel, per_w_chip=r(per_w_chip, 4), per_w_sys=r(per_w_sys, 4), per_usd_hgx_b200=r(per_usd_b200, 4),
            bw_ratio=r(8.0 / 3.35, 4), mem_ratio=r(186 / 80, 4),
            pj_gb200=r(1667 / 2500, 3), pj_h100=r(1275 / 989.5, 3))

# ---------------------------------------------------------------- (e) the price list, with derived peak per dollar
PRICES = [  # chip id for peaks, label, $ per hour, unit, provider and terms, date read, source
    ('rtx5090', 'RTX 5090', 1.39, 'GPU-hour', 'RunPod Secure Cloud, on demand', '2026-12-18', 'https://www.runpod.io/pricing'),
    ('a100', 'A100 SXM 80GB', 3.19, 'GPU-hour', 'Lambda, "NVIDIA HGX A100" 80 GB 8-GPU instance, on demand', '2026-12-19', 'https://lambda.com/pricing'),
    ('a100', 'A100 SXM 80GB', 2.79, 'GPU-hour', 'Lambda, 8-GPU instance, on demand (the earlier reading)', '2026-10-05', 'https://lambda.ai/pricing'),
    ('h100', 'H100 SXM', 4.59, 'GPU-hour', 'Lambda, "NVIDIA HGX H100" 8-GPU instance, on demand', '2026-12-19', 'https://lambda.com/pricing'),
    ('h100', 'H100 SXM', 3.99, 'GPU-hour', 'Lambda, 8-GPU instance, on demand (the earlier reading)', '2026-10-05', 'https://lambda.ai/pricing'),
    ('h100', 'H100', 4.50, 'GPU-hour', 'Nebius, on demand (was $3.85 before 1 October 2026)', '2026-10-19', 'https://nebius.com/prices'),
    ('h200', 'H200', 5.40, 'GPU-hour', 'Nebius, on demand (was $4.50 before 1 October 2026)', '2026-10-19', 'https://nebius.com/prices'),
    ('b200', 'B200 (HGX B200)', 7.69, 'GPU-hour', 'Lambda, "NVIDIA HGX B200" 8-GPU instance, on demand', '2026-12-19', 'https://lambda.com/pricing'),
    ('b200', 'B200 (HGX B200)', 6.69, 'GPU-hour', 'Lambda, 8-GPU instance, on demand (the earlier reading)', '2026-10-05', 'https://lambda.ai/pricing'),
    ('h100', 'H100 SXM (CoreWeave)', 8.07, 'GPU-hour', 'CoreWeave, "NVIDIA HGX H100" 8-GPU instance at $64.56 an hour, on demand (about $6.16 per GPU before 1 December 2026, by a price tracker)', '2026-12-28', 'https://www.coreweave.com/pricing'),
    ('b200', 'B200 (CoreWeave)', 14.38, 'GPU-hour', 'CoreWeave, "NVIDIA HGX B200" 8-GPU instance at $115.04 an hour, on demand (about $8.60 per GPU before 1 December 2026, by a price tracker)', '2026-12-28', 'https://www.coreweave.com/pricing'),
    ('b200', 'B200 (AWS P6-B200)', 14.208, 'GPU-hour', 'AWS EC2 Capacity Blocks (reserved ahead for fixed days, price fixed at purchase), US East (N. Virginia), $14.208 per accelerator-hour; the page lists $15.629 from 7 January 2027 in all regions but Mumbai and Hyderabad', '2026-12-28', 'https://aws.amazon.com/ec2/capacityblocks/pricing/'),
    ('h100', 'H100 (Crusoe)', 4.50, 'GPU-hour', 'Crusoe, on demand (about $3.90 before 1 December 2026, by a price tracker)', '2026-12-28', 'https://www.crusoe.ai/cloud/pricing'),
    ('h200', 'H200 (Crusoe)', 5.40, 'GPU-hour', 'Crusoe, on demand (about $4.29 before 1 December 2026, by a price tracker)', '2026-12-28', 'https://www.crusoe.ai/cloud/pricing'),
    ('b200', 'B200 (RunPod)', 8.99, 'GPU-hour', 'RunPod Secure Cloud, on demand (about $7.99 before 26 November 2026, by a price tracker)', '2026-12-28', 'https://www.runpod.io/pricing'),
    ('tpuv5e', 'TPU v5e', 1.20, 'chip-hour', 'Google Cloud, us-central1, on demand', '2026-10-05', 'https://cloud.google.com/tpu/pricing'),
    ('tpuv6e', 'TPU v6e (Trillium)', 2.70, 'chip-hour', 'Google Cloud, us-east1, on demand', '2026-10-05', 'https://cloud.google.com/tpu/pricing'),
    ('tpuv5p', 'TPU v5p', 4.20, 'chip-hour', 'Google Cloud, us-east5, on demand', '2026-10-05', 'https://cloud.google.com/tpu/pricing'),
    ('tpu7x', 'TPU7x (Ironwood)', 12.00, 'chip-hour', 'Google Cloud, us-central1, on demand', '2026-10-05', 'https://cloud.google.com/tpu/pricing'),
]
prices = []
for cid, lab, usd, unit, terms, date, src in PRICES:
    c = CH[cid]
    prices.append(dict(id=cid, name=lab, usd=usd, unit=unit, terms=terms, date=date, src=src,
                       tf_per_usd=r(c['peaks']['bf16'] / usd, 4), tbs_per_usd=r(c['bw'] / usd, 4)))
# cost per million tokens (lesson 6's formula) at measured rates on the bench and a bandwidth ceiling on an H100
TOK = [
    dict(what='0.5B guest, batch 1, the bench (measured 416 tokens/s)', tps=416, usd=1.39),
    dict(what='0.5B guest, batch 64, the bench (measured 22,670 tokens/s)', tps=22670, usd=1.39),
    dict(what='7B guest, batch 64, the bench (measured 3,665 tokens/s)', tps=3665, usd=1.39),
]
for t in TOK:
    t['usd_per_m'] = r(t['usd'] / (t['tps'] * 3600) * 1e6, 3)

D = dict(about='written by src/sizing.py; do not edit by hand', bench=BENCH, atlas=atlas, work=work, ridges=ridges,
         rate=r(RATE, 5), ckpt=CKPT, presets=PRESETS, price=PRICE, peak=PEAK, sized=sized, goodput=gp, serve=SERVE, served=serve,
         norm=norm, prices=prices, tok=TOK, spre=SPRE, served_c=served_c, chips405=chips405, chips405_b300max=chips405_b300max,
         mbu64=MBU64, mbu64_ds=MBU64_DS, l405_meta90=l405_meta90)
os.makedirs(os.path.join(HERE, 'out'), exist_ok=True)
json.dump(D, open(os.path.join(HERE, 'out', 'expected.json'), 'w'), indent=1)
open(os.path.join(HERE, 'parts', '22_js_cs_data.js'), 'w').write(
    '// written by src/sizing.py from chips/chips.json and the course world; do not edit by hand\nwindow.CSD=' +
    json.dumps(D, separators=(',', ':')) + ';\n')
if __name__ == '__main__':
    for w in work:
        print(w)
    print(ridges)
    for k, v in sized.items():
        print(k, v)
    for k, v in gp.items():
        print(k, v)
    print(norm)
    for p in prices:
        print(p['name'], p['usd'], p['date'], p['tf_per_usd'], p['tbs_per_usd'])
    print(TOK)
    print(serve)
    for k, v in served_c.items():
        print(k, v)
    print(chips405, chips405_b300max, MBU64, MBU64_DS, l405_meta90)
