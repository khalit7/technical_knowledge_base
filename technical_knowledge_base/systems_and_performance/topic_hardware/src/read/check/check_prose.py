#!/usr/bin/env python3
"""Checks for the Advanced tab (the old Reading tab, moved there on 2026-12-18 when lesson 0 took the Reading tab): (1) the built page embeds exactly out/expected.json as window.RDH;
(2) every hand-written number in the Reading prose that comes from a computation matches the reference.
Run: python3 src/read/check/check_prose.py (after recompute.py and build.sh)."""
import json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
READ = os.path.dirname(HERE)
page = open(os.path.join(READ, '..', '..', 'index.html'), encoding='utf-8').read()
E = json.load(open(os.path.join(READ, 'out', 'expected.json')))
m = re.search(r'window\.RDH=(\{.*?\});\n', page)
emb = json.loads(m.group(1))
ok = emb == E
print('embedded data equals expected.json:', ok)
bad = 0 if ok else 1
read = page[page.index('id="t-adv"'):page.index('id="t-roof"')]   # the Advanced tab (t-chips, after it until 2026-12-19, moved to lesson 13)
s, a, mem = E['step'], E['ar'], {x['id']: x for x in E['mem']}
U = {u['id']: u for u in E['tile']['units']}
R = {(r['name'], r['fmt']): r['ridge'] for r in E['ridge']}
P = {p['name']: p for p in E['price']}
ft = E['ft']['runs']
checks = [  # (text that must appear in the Reading tab, value it states, reference value, tolerance as a fraction)
    ('8,030,261,248 parameters', 8030261248, E['model']['N'], 0),
    ('524,288 tokens in all', 524288, s['tokens'], 0),
    ('2.53 &times; 10<sup>16</sup> FLOPs', 2.53e16, s['flops_6nd'], .003),
    ('128.5 GB of state', 128.5e9, s['states'], .001),
    ('16.06 GB of gradients', 16.06e9, s['bytes_bf16'], .001),
    ('dense BF16 peak: <span class="hl">64 s</span>', 64, s['step_1gpu'], .01),
    ('8.0 s on 8 and 1.0 s on 64', 8.0, s['step_8gpu'], .01),
    ('8.0 s on 8 and 1.0 s on 64', 1.0, s['step_64gpu'], .01),
    ('329.7 GFLOP/s at the 5,152 MHz', 329.7, U['cpu']['gflops_spec'], .001),
    ('measured 296.8 GFLOP/s on one core', 296.8, U['cpu']['meas'], .001),
    ('66.5 TFLOP/s / 170 = 391 GFLOP/s', 391, U['sm']['meas'], .002),
    ('by a factor of 31', 31, E['bench']['gpu_fp32'] * 1e3 / E['bench']['cpu_8'], .02),
    ('The H100 clock, 1.83 GHz', 1.83, E['tile']['h100_clock'], .002),
    ('about 1.7 times sooner', 1.75, U['cpu']['ns'] / U['sm']['ns'], .03),
    ('<b>910 ns: one RTX 5090', 910, U['sm']['ns'], .002),
    ('<b>1,590 ns: the CPU core', 1590, U['cpu']['ns'], .002),
    ('90% of its 329.7 peak', .90, U['cpu']['meas'] / U['cpu']['gflops_spec'], .01),
    ('4.8 ms, so at most about 209 tokens', 209, mem['h100']['tps'], .005),
    ('took 84 &micro;s at batch 1, reading weights at 1,601 GB/s', 1601, E['bench_linear']['b1_gbs'], .001),
    ('took only 101.5 &micro;s, 169.3 TFLOP/s', 101.5, E['bench_linear']['b128_us'], .001),
    ('ridge of 295', 295, R[('H100 SXM', 'BF16')], .005),
    ('A100 (153)', 153, R[('A100 SXM 80GB', 'BF16')], .005),
    ('B200 (281)', 281, R[('B200 (HGX)', 'BF16')], .005),
    ('FP8 is 562.5, at FP4 1,125', 562.5, R[('B200 (HGX)', 'FP8')], .001),
    ('announced Rubin falls further, to 208', 208, R[('Rubin (announced; 19.2 TB/s as revised)', 'BF16')], .003),
    ('ridge 131', 131, R[('RTX 5090 (measured, the bench)', 'BF16')], .003),
    ('400 / 989.5 = 40.4%', .404, E['mfu_llama'], .002),
    ('8 H100s are 28.1 GB per GPU', 28.1e9, a['ring_factor'] * a['S'], .002),
    ('0.56 s over one 400 Gb/s NIC', .56, a['t']['ib'], .01),
    ('(62.5 ms on NVLink 4)', .0625, a['t']['nvlink'], .002),
    ('62.5 ms over NVLink 4', .0625, a['t']['nvlink'], .002),
    ('that would be 255 ms', .255, a['pcie_2gpu'], .002),
    ('flows at 13.2 GB/s', 13.2e9, a['bench_gbps'], .003),
    ('about 1.22 s', 1.22, a['bench_2gpu'], .005),
    ('about 466,000', 466000, E['ladder']['gw_gpus'], .002),
    ('about 1,050 EF', 1050, E['ladder']['gw_ef'], .002),
    ('8 H100s at 40% MFU: 4.0 hours', 3.95, ft['H100 SXM']['hours'], .01),
    ('On 8 B200s (2,250 TFLOPS dense each): 1.7 hours', 1.74, ft['B200 SXM']['hours'], .03),
    ('about $145 on H100s', 145, ft['H100 SXM']['usd'], .005),
    ('about $107 on B200s', 107, ft['B200 SXM']['usd'], .01),
    ('its tensor cores sit idle 99.7%', .997, 1 - 1 / R[('H100 SXM', 'BF16')], .001),
]
for txt, said, ref, tol in checks:
    present = txt in read or txt in page  # captions written by the Reading scripts live in the script parts
    good = present and (abs(said - ref) <= tol * abs(ref) + 1e-12)
    if not good:
        bad += 1
    print(('OK  ' if good else 'BAD ') + txt + ('' if present else '   (text not found)') + '   stated %g, reference %g' % (said, ref))
print('FAIL' if bad else 'ALL OK', bad)
sys.exit(1 if bad else 0)
