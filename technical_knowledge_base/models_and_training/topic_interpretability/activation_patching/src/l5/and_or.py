"""and_or.py: denoising and noising on two circuits of three units, by hand (no model, no training).
Units A and B read the input; C = A AND B (or A OR B) is the output. Clean input: A = 1, B = 1, so C = 1.
Corrupted input: A = 0, B = 0, so C = 0. A patch copies one unit's value from the source run into the target run and
recomputes the units after it. Denoising: clean into corrupted (is the unit enough?). Noising: corrupted into clean
(is the unit needed?). Writes out/and_or.json."""
import json, os

def run(gate, a, b, patch=None):
    u = dict(A=a, B=b)
    if patch and patch[0] in u: u[patch[0]] = patch[1]          # copy in A or B
    u["C"] = (u["A"] and u["B"]) if gate == "AND" else (u["A"] or u["B"])
    if patch and patch[0] == "C": u["C"] = patch[1]              # copy in C
    return u["C"]

out = {}
for gate in ("AND", "OR"):
    clean, corr = dict(A=1, B=1), dict(A=0, B=0)
    clean["C"], corr["C"] = run(gate, 1, 1), run(gate, 0, 0)
    rows = {}
    for unit in ("A", "B", "C"):
        den = run(gate, 0, 0, (unit, clean[unit]))                # corrupted run, one clean unit
        noi = run(gate, 1, 1, (unit, corr[unit]))                 # clean run, one corrupted unit
        rows[unit] = dict(denoise_C=den, noise_C=noi, enough=den == clean["C"], needed=noi != clean["C"])
    out[gate] = rows
    print(gate, "clean C =", clean["C"], "corrupted C =", corr["C"])
    for unit, r in rows.items():
        print("  %s  denoise -> C=%d (%s)   noise -> C=%d (%s)" % (unit, r["denoise_C"], "enough" if r["enough"] else "not enough",
                                                                  r["noise_C"], "needed" if r["needed"] else "not needed"))
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "out", "and_or.json"), "w"), indent=1)
