"""phases.py: the three phases of each seed from out/curves_<run>.json, by rules stated on the page (section 6):
memorisation ends at the step of the lowest excluded loss (train pairs); circuit formation ends (cleanup starts) at the first
later step where the excluded loss is above ln 113 (a uniform guess); cleanup ends at the first step after test accuracy 0.99
where the sum of squared weights falls by less than 5 per 100 steps over the next 500 steps. Imported by make_l9_data.py."""
import json, math, os
HERE = os.path.dirname(os.path.abspath(__file__))
def curves(run): return json.load(open(os.path.join(HERE, 'out', f'curves_{run}.json')))
def phases(run):
    d = curves(run); R = d['rows']; st = [r[0] for r in R]
    first = lambda cond, start=0: next((R[i][0] for i in range(start, len(R)) if cond(R[i], i)), None)
    i_m = min(range(1, len(R)), key=lambda i: R[i][7]); m_end = st[i_m]
    c_end = first(lambda r, i: r[7] > math.log(113), i_m)
    i99 = next(i for i in range(len(R)) if R[i][4] >= 0.99)
    cl_end = first(lambda r, i: i + 5 < len(R) and (R[i][9] - R[i + 5][9]) / 5 < 5, i99)
    return dict(mem_end=m_end, circuit_end=c_end, cleanup_end=cl_end,
                restricted_acc_half=first(lambda r, i: r[6] >= 0.5), test_acc_half=first(lambda r, i: r[4] >= 0.5),
                test_acc_99=st[i99], excluded_min=R[i_m][7],
                test_acc_at_restricted_half=next(r[4] for r in R if r[6] >= 0.5),
                wsq_peak=max(r[9] for r in R), wsq_final=R[-1][9], wsq_at_cend=next(r[9] for r in R if r[0] == c_end),
                wsq_at_clend=next(r[9] for r in R if r[0] == cl_end))
if __name__ == '__main__':
    for s in range(5): print(s, phases(f'seed{s}'))
