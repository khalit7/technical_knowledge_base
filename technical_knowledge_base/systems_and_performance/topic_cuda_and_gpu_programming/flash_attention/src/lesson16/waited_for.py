"""Section 8: which instruction's result do the waiting warps of flash wait for? Reads a report of Nsight Compute with samples for each instruction (reason short_scoreboard), and looks
backwards from each waiting instruction for the last one that wrote a register it reads. usage: python waited_for.py <report> <folder of ncu_report.py>"""
import collections, re, sys; sys.path.insert(0, sys.argv[2]); import ncu_report
what = {'LDSM': 'dealing (ldmatrix)', 'SHFL': 'shuffles (max_of_4, sum_of_4)', 'MUFU': 'special functions (exp, division)'}
done = set()
for a in ncu_report.load_report(sys.argv[1]).range_by_idx(0):
    if a.name() not in ('flash', 'flash_wide') or a.name() in done: continue
    done.add(a.name())
    m = a.metric_by_name('smsp__pcsamp_warps_issue_stalled_short_scoreboard'); ids = m.correlation_ids(); at = sorted((ids.as_uint64(i), m.as_uint64(i)) for i in range(m.num_instances())); c = collections.Counter(); wrote = {}
    lines = []; pc = min(p for p, _ in at); last = max(p for p, _ in at); n = dict(at)
    while pc <= last:
        try: lines.append((pc, a.sass_by_pc(pc)))
        except Exception: pass
        pc += 16
    for pc, s in lines:
        s = re.sub(r'^\s*@!?U?P\w+ ', '', s.strip()); op = s.split('.')[0].split()[0]; r = [int(x) for x in re.findall(r'\bR(\d+)', s)]; wide = 4 if op == 'HMMA' else 1
        src = r if op in ('ST', 'STG', 'STL') else r[1:]
        if n.get(pc):
            span = [q + d for i, q in enumerate(src) for d in range((2 if i < 2 else 4) if op == 'HMMA' else 1)]; slow = [wrote[q] for q in span if q in wrote and wrote[q][1] in what]; c[what[max(slow)[1]] if slow else 'other'] += n[pc]
        if r and op not in ('ST', 'STG', 'STL'):
            for d in range(4 if op in ('HMMA', 'LDSM') else 2 if '.WIDE' in s or '.64' in s else 1): wrote[r[0] + d] = (pc, op)   # one ldmatrix fills four registers
    t = sum(c.values()); print(a.name(), '| short_scoreboard samples', t, '|', ' | '.join(f'{k} {100 * v / t:.0f} %' for k, v in c.most_common()))
