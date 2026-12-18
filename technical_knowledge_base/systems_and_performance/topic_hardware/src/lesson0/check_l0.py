#!/usr/bin/env python3
"""Lesson 0 (the Reading tab): every number the prose states from a measurement or a calculation matches
lesson0/out/l0.json (written by l0_numbers.py from the world's numbers.json and out/issue.json), and the
built page embeds the same data as window.L0D.
Run after l0_numbers.py and build.sh:  python3 src/lesson0/check_l0.py"""
import html, json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
page = open(os.path.join(HERE, '..', '..', 'index.html'), encoding='utf-8').read()
L = {k: (v['value'] if isinstance(v, dict) and 'value' in v else v) for k, v in json.load(open(os.path.join(HERE, 'out', 'l0.json'))).items()}
NAMES = json.load(open(os.path.join(HERE, 'out', 'names.json')))
emb = json.loads(re.search(r'window\.L0D=(\{.*?\});\n', page).group(1))
bad = 0 if all(emb.get(k) == v for k, v in L.items()) else 1
print('embedded L0D equals out/l0.json:', not bad)
read = page[page.index('id="t-read"'):page.index('id="t-adv"')]
text = html.unescape(re.sub(r'<[^>]+>', '', read))
checks = [  # (text in the Reading tab, value it states, key in l0.json, tolerance as a fraction)
    ('It takes 5.77 ms', 5.77, 'eager_ms', .002), ('about 4.5 microseconds', 4.5, 'math_us', .02), ('takes 0.59 ms', 0.59, 'floor_ms', .01),
    ('494,032,768 weights', 494032768, 'params', 0), ('2 bytes each: 988 MB', 988.1, 'weight_mb', .001),
    ('24 identical layers of 29.8 MB', 29.8, 'per_layer_mb', .001), ('then a 272 MB output layer', 272.3, 'emb_mb', .002),
    ('and holds 1.97 MB', 1.97, 'cache_mb', .001), ('2 = 12,288 bytes', 12288, 'kv_pos_bytes', 0), ('about 173 tokens a second', 173, 'tps_eager', .003),
    ('is faster: 4.80 ms', 4.80, 'default_ms', .002), ('÷ 981 = 4.89 µs', 4.89, 'default_cpu_us_per_kernel', .003), ('with 2.19 ms of them on the GPU', 2.19, 'default_kernel_ms', .003), ('981 kernels', 981, 'default_kernels', 0),
    ('988 MFLOP', 988.0, 'mflop_weights', .001), ('11.1 MFLOP', 11.1, 'mflop_attn', .005), ('0.999 GFLOP', 0.999, 'gflop_token', .001),
    ('220.7 TFLOP/s at 8,192', 220.7, 'mm_tflops', .001), ('took 4.98 ms each', 4.98, 'mm_ms', .002), ('2,647 MHz', 2647, 'mm_mhz', 0),
    ('= 230.4 TFLOP/s', 230.4, 'mm_peak_at_clock', .001), ('reaches 96% of it', 96, 'mm_fraction', .01),
    ('about 1,270 times longer', 1270, 'eager_over_math', .01),
    ('1,684 GB/s (the GPU at 2,925 MHz, 402 W', 1684, 'dram_gbps', 0), ('= 131 FLOPs in the time', 131, 'gpu_ratio', .005),
    ('an intensity of about 1', 1.01, 'intensity', .02), ('= 8.40 ms', 8.40, 'q7_floor_ms', .002), ('10.78 ms as a CUDA graph', 10.78, 'q7_graph_ms', .002),
    ('78% of the floor', 78, 'q7_util_pct', .01), ('its matmuls alone at 93% (1,565 GB/s)', 1565, 'q7_mm_gbps', 0), ('at 93% (1,565', 93, 'q7_mm_pct', .01), ('1.09 GB of them its input table', 1.09, 'q7_emb_gb', .005), ('one row (7 KB)', 7, 'q7_row_kb', .05), ('it reads 14.14 GB', 14.14, 'q7_read_gb', .001), ('= 14.15 GB; ', 14.15, 'q7_total_gb', .001), ('14.15 GB ÷ 3.35 TB/s = 4.2 ms', 4.2, 'q7_h100_floor_ms', .02), ('graphed0.06 ms8.40 ms', 0.06, 'q7_math_ms', .1), ('78% for the 7B', 78, 'q7_util_pct', .01), ('about 0.30 ms', 0.30, 'h100_floor_ms', .02), ('about 17.5 ms per token', 17.5, 'b200_70b_ms', .01),
    ('1,205 kernels', 1205, 'kernels', 0), ('busy for 2.45 ms', 2.45, 'kernel_ms', .002), ('2.03 µsthe average', 2.03, 'gpu_us_per_kernel', .005),
    ('the CPU needs 5.61 ms to issue', 5.61, 'issue_eager_ms', .002), ('1,205 × 2.63 µs = 3.17 ms of CPU', 3.17, 'launch_pred_ms', .003), ('the eager step is 5.77 ms', 5.77, 'wall_eager_ms', .002), ('the last one 0.15 ms after', 0.15, 'tail_ms', .05), ('4.66 µsCPU time per kernel', 4.66, 'cpu_us_per_kernel', .005),
    ('busy 42% of the step', 42, 'gpu_busy_pct', .02), ('add up to 2.39 ms of it', 2.39, 'graph_kernel_ms', .003), ('2.63 µsa bare launch', 2.63, 'launch_us', .001),
    ('= 3.17 ms of the 5.61', 3.17, 'launch_total_ms', .002), ('the other 2.4 ms', 2.4, 'python_ms', .03), ('costs the CPU 0.05 ms', 0.05, 'issue_graph_ms', .1),
    ('0.87 µs apart', 0.87, 'launch_graph_us', .01), ('own time: 2.40 ms', 2.40, 'graph_ms', .003), ('2.4 times faster', 2.4, 'graph_speedup', .02),
    ('412 GB/s, 24%', 412, 'graph_gbps', .005), ('0.96 µsthe shortest', 0.96, 'tiny_gpu_us', .001), ('1,012a few thousand numbers each (under 10 KB)about 01.005 ms', 1.005, 'acct_tiny_ms', .002), ('272.3 MB0.162 ms0.168 ms (96%', 0.168, 'acct_head_ms', .003), ('715.8 MB0.425 ms0.905 ms (47%)', 0.905, 'acct_layer_ms', .003), ('0.001 ms0.313 ms (13.1 µs each)', 0.313, 'acct_attn_ms', .003), ('still leave about 1.4 ms, 2.4 times', 1.4, 'acct_without_tiny_ms', .02), ('the 168 smaller ones (0.2 to 8.7 MB each) at 47%', 47, 'acct_layer_pct', .01), ('lose 0.48 ms', 0.48, None, .02),
    ('take 1.16 and 0.38 ms', 1.16, 'b64_tiny_ms', .005), ('about 8,400 tokens per GPU', 8400, 'train_bwd_tok_75ms', .01), ('plus 9.2 MB of KV cache', 9.2, 'q7_kv_mb', .01), ('KV cache (160 positions', 9.2, 'q7_kv_mb', .01), ('256 on the 8 cores used here', 256, 'cpu_fma_tick_8', 0), ('66 times less than batch 1 eager', 66, 'je_over_j64', .01), ('0.65 ms', 0.65, 'pf64_floor_ms', .01), ('the 101 MB of KV cache', 100.7, 'pf64_cache_mb', .01), ('0.012 ms', 0.012, 'acct_gaps_ms', .05), ('plus 96 split-K reduce helpers', 96, None, 0), ('take 1.24 ms, reading the weights at 47%', 1.24, 'b64_mm_ms', .005), ('4.79 µs with the static', 4.79, 'wall_us_per_kernel', .003), ('2.82 ms a step', 2.82, 'b64_graph_ms', .002), ('17% longer than at batch 1', 17, 'b64_growth_pct', .03), ('still 4.3 times its floor', 4.3, 'b64_over_floor', .02),
    ('22,670 tokens a second, 54 times', 22670, 'b64_tps', 0), ('0.29 ms at the measured peak', 0.29, 'b64_math_ms', .02), ('from 0.59 to 0.66 ms', 0.66, 'b64_floor_ms', .01),
    ('in 41.5 ms: 142 TFLOP/s, 64%', 41.5, 'pf64_ms', .002), ('read: 5.9 TFLOP', 5.9, None, .01), ('= 295 FLOPs per byte', 295, 'h100_ridge', .005),
    ('fixed 9.4 µs', 9.4, 'ar_floor_us', .005), ('flow at 13.2 GB/s', 13.2, 'ar_gbps', .005), ('= 75 ms (calculated', 75, 'ar_grad_ms', .01),
    ('128 times faster', 128, 'dram_over_ar', .01), ('31.5 GB/s each way', 31.5, 'pcie_raw_gbps', .002), ('reaches 28.9 GB/s', 28.9, 'h2d_gbps', .002),
    ('25.8 GB/s; the all-reduce', 25.8, 'p2p_gbps', .002), ('34 times the bench', 34, 'h100_over_ar', .02), ('about 2.2 ms at full speed', 2.2, 'h100_grad_ms', .03),
    ('810 GB', 810, 'l405_gb', .002), ('draws 10 W at 195 MHz', 10, 'idle_w', 0), ('it draws 239 W', 239, 'j1_w', .002), ('416574 mJ', 574, 'j1_mj', .002), ('(416 and 22,550 here', 416, 'j1_tps', .003), ('rose 54 times', 54, 'j_tps_x', .02), ('costs 40 times less energy', 40, 'j_mj_x', .03),
    ('22,55014.2 mJ', 14.2, 'j64_mj', .005), ('177930 mJ', 930, 'je_mj', .002), ('about 3.8 ms', 3.8, 'h100_grad8_ms', .02), ('1.31 TFLOP/s, 0.6%', 0.59, 'q7_arith_pct', .07), ('about 0.34% of its', 0.34, 'q7_h100_arith_pct', .02), ('for the 7B guest 14.1 GFLOP', 14.1, 'q7_gflop', .005), ('draws only 495 W', 495, 'zero_w', .002), ('reaches 245', 245, 'zero_tflops', .002),
    ('10% under the 2,932 MHz', 10, 'clock_drop_pct', .05), ('2,121 GFLOP/s (billions', 2121, 'cpu8_gflops', 0), ('66.5 TFLOP/s (trillions', 66.5, 'gpu_fp32_tflops', .002),
    ('31 times more', 31, 'cpu_vs_gpu_fp32', .02), ('about 1.0 µs', 1.01, 'h100_math_us', .02),
]
for t, said, key, tol in checks:
    present = t in text
    ref = L[key] if key else (L['acct_layer_ms'] - L['acct_layer_floor_ms'] if t.startswith('lose') else NAMES['batch']['64']['matmul_kernels'] - NAMES['batch']['1']['matmul_kernels'] if 'helper' in t else L['pf64_tflops'] * L['pf64_ms'] / 1e3)
    good = present and abs(said - ref) <= tol * abs(ref) + 1e-9
    bad += 0 if good else 1
    print(('OK  ' if good else 'BAD ') + t + ('' if present else '   (text not found)') + f'   stated {said:g}, l0.json {ref:g}')
BM = NAMES['batch1_by_matrix']  # lesson0/m_l0_names.py: each batch-1 matrix's kernel time, a separate profile run
for t, said, ref in [('at least about 2.8 µs', 2.8, BM['k']['us_each']), ('the 0.23 MB ones read at 5%', 5, BM['k']['gb_per_s'] / 16.84),
                     ('the 1.6 MB ones at 28 to 29%', 28, BM['q']['gb_per_s'] / 16.84), ('the 1.6 MB ones at 28 to 29%', 29, BM['o']['gb_per_s'] / 16.84), ('0.14 µs the bytes at full speed', 0.14, BM['k']['matrix_mb'] / 1684), ('the 8.7 MB ones at 57 to 64%', 57, BM['down']['gb_per_s'] / 16.84),
                     ('the 8.7 MB ones at 57 to 64%', 64, BM['up']['gb_per_s'] / 16.84), ('0.23 MB in 2.8 µs, 82 GB/s', 82, BM['k']['gb_per_s']),
                     ('1.61 MB in 3.2 to 3.4 µs, 480 to 500 GB/s', 480, BM['q']['gb_per_s']), ('8.72 MB in 8.1 to 9.1 µs, 950 to 1,080 GB/s', 9.1, BM['down']['us_each']),
                     ('272 MB in 169 µs, 1,610 GB/s', 1610, BM['output layer']['gb_per_s'])]:
    present = t in text
    good = present and abs(said - ref) <= max(.5, .01 * abs(ref))
    bad += 0 if good else 1
    print(('OK  ' if good else 'BAD ') + t + ('' if present else '   (text not found)') + f'   stated {said:g}, names.json {ref:g}')
print('FAIL' if bad else 'ALL OK', bad)
sys.exit(1 if bad else 0)
