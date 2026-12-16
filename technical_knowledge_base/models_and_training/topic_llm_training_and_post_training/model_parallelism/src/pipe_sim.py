#!/usr/bin/env python3
"""pipe_sim.py: a small pipeline-schedule simulator, the check behind the lesson's timelines (sections 2 and 3).

Run from src/: python3 pipe_sim.py   (CPU; writes out/pipe_sim.json; the page's JavaScript runs the same algorithm and
src/check_page.mjs compares the two)

p GPUs, v chunks of layers per GPU (virtual stage s lives on GPU s mod p), m micro-batches. A chunk's forward takes
F / v and its backward B / v time units (F = 1, B = 2: a backward costs about twice a forward, lesson 1);
communication is free. Each GPU runs a fixed ordered list of tasks, each as soon as its inputs exist:
  forward (s, i) needs forward (s - 1, i);  backward (s, i) needs forward (s, i) and backward (s + 1, i)
Schedules (the task lists):
  gpipe        every forward in micro-batch order, then every backward
  1f1b         PipeDream-Flush (Narayanan et al. 2021): GPU r runs p - r - 1 warm-up forwards, then alternates one
               forward and one backward, then the remaining backwards
  interleaved  Megatron-LM's interleaved 1F1B (Narayanan et al. 2021, as in megatron/core schedules): micro-batches
               go through the chunks in groups of p; warm-up (p - r - 1) * 2 + (v - 1) * p chunk-forwards
Reports the step time, the idle share of each GPU's timeline, the most micro-batch activations a GPU holds at once,
against the formulas idle = (p - 1) / (v m + p - 1), Megatron's bubble = (p - 1) / (v m) of the ideal time.
"""
import json, os
from fractions import Fraction as Fr


def tasks(p, m, v, sched):
    L = {r: [] for r in range(p)}
    if sched == "gpipe":
        for r in range(p):
            L[r] = [("F", r, i) for i in range(m)] + [("B", r, i) for i in range(m)]
    elif sched == "1f1b":
        for r in range(p):
            w = min(p - r - 1, m)
            seq = [("F", r, i) for i in range(w)]
            for j in range(m - w):
                seq += [("F", r, w + j), ("B", r, j)]
            seq += [("B", r, j) for j in range(m - w, m)]
            L[r] = seq
    elif sched == "interleaved":
        assert m % p == 0, "Megatron's interleaved schedule needs m divisible by p"
        tot = m * v
        def chunk(k, fwd):
            c = (k % (p * v)) // p
            return c if fwd else v - c - 1
        def mb(k):
            return (k // (p * v)) * p + k % p
        for r in range(p):
            w = min((p - r - 1) * 2 + (v - 1) * p, tot)
            seq = [("F", chunk(k, True) * p + r, mb(k)) for k in range(w)]
            for j in range(tot - w):
                seq += [("F", chunk(w + j, True) * p + r, mb(w + j)), ("B", chunk(j, False) * p + r, mb(j))]
            seq += [("B", chunk(j, False) * p + r, mb(j)) for j in range(tot - w, tot)]
            L[r] = seq
    return L


def simulate(p, m, v=1, sched="1f1b", F=Fr(1), B=Fr(2)):
    S = p * v
    L = tasks(p, m, v, sched)
    done, free, ptr, trace = {}, {r: Fr(0) for r in range(p)}, {r: 0 for r in range(p)}, {r: [] for r in range(p)}
    dur = {"F": F / v, "B": B / v}
    held = {r: 0 for r in range(p)}; peak = {r: Fr(0) for r in range(p)}
    left = sum(len(x) for x in L.values())
    while left:
        progress = False
        for r in range(p):
            if ptr[r] >= len(L[r]): continue
            k, s, i = L[r][ptr[r]]
            deps = [("F", s - 1, i)] if k == "F" and s > 0 else []
            if k == "B":
                deps = [("F", s, i)] + ([("B", s + 1, i)] if s < S - 1 else [])
            if all(d in done for d in deps):
                t0 = max([free[r]] + [done[d] for d in deps])
                t1 = t0 + dur[k]
                done[(k, s, i)] = t1; free[r] = t1; ptr[r] += 1; left -= 1; progress = True
                trace[r].append(dict(k=k, s=s, i=i, t0=float(t0), t1=float(t1)))
                held[r] += 1 if k == "F" else -1
                peak[r] = max(peak[r], Fr(held[r], v))      # in units of one micro-batch through a whole stage
        assert progress, f"deadlock in {sched} p={p} m={m} v={v}"
    T = max(free.values())
    ideal = m * (F + B)
    return dict(p=p, m=m, v=v, sched=sched, time=float(T), ideal=float(ideal), idle_share=float((T - ideal) / T),
                bubble_over_ideal=float((T - ideal) / ideal), formula_idle=float(Fr(p - 1, v * m + p - 1)),
                formula_megatron=float(Fr(p - 1, v * m)), peak_held=[float(peak[r]) for r in range(p)]), trace


if __name__ == "__main__":
    out = {"cases": [], "traces": {}}
    cases = [(4, 1, 1, "gpipe"), (4, 8, 1, "gpipe"), (4, 8, 1, "1f1b"), (4, 8, 2, "interleaved"), (2, 1, 1, "gpipe"),
             (2, 4, 1, "1f1b"), (2, 16, 1, "1f1b"), (8, 20, 1, "1f1b"), (8, 24, 2, "interleaved"), (16, 16, 1, "1f1b"),
             (16, 32, 1, "1f1b"), (16, 16, 2, "interleaved"), (16, 16, 4, "interleaved"), (4, 16, 1, "gpipe"), (4, 16, 1, "1f1b")]
    for c in cases:
        r, tr = simulate(*c)
        out["cases"].append(r)
        if c[0] <= 4:
            out["traces"]["%s_p%d_m%d_v%d" % (c[3], c[0], c[1], c[2])] = tr
        print("%-12s p=%2d m=%2d v=%d  idle %.4f (formula %.4f)  bubble/ideal %.4f (formula %.4f)  peak held %s" %
              (c[3], c[0], c[1], c[2], r["idle_share"], r["formula_idle"], r["bubble_over_ideal"], r["formula_megatron"],
               [round(x, 2) for x in r["peak_held"]]))
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out", "pipe_sim.json")
    json.dump(out, open(p, "w"), indent=1)
