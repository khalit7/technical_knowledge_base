"""inherited.py: recomputes the published-law numbers this lesson keeps from the old Pretraining page (its section 3) and
the root's Scaling calculator notes, so every one traces to a script here (stdlib only). Writes out/inherited.json.

Constants: Hoffmann et al. 2022 Approach 3, unrounded (from the TeX source, as quoted by Besiroglu et al. 2024) and
rounded (Eq. 10); Besiroglu et al. 2024's refit. Kaplan et al. 2020: compute-efficient N = 1.3e9 (C_min in PF-days)^0.73
with C_min = C/2, as Chinchilla's appendix D.4 reads it. Sardana et al. 2024: minimise 6 N D_tr + 2 N D_inf on the
iso-loss curve L(N, D_tr) = l (a ternary search in log N)."""
import json, math, os

HERE = os.path.dirname(os.path.abspath(__file__))
FITS = {"hoffmann": dict(E=1.6934, A=406.401, B=410.7228, a=0.33917084, b=0.2849083),
        "hoffmann_rounded": dict(E=1.69, A=406.4, B=410.7, a=0.34, b=0.28),
        "besiroglu": dict(E=1.8172, A=482.01, B=2085.43, a=0.3478, b=0.3658)}
L = lambda f, N, D: f["E"] + f["A"] / N ** f["a"] + f["B"] / D ** f["b"]


def opt(f, C):
    G = (f["a"] * f["A"] / (f["b"] * f["B"])) ** (1 / (f["a"] + f["b"]))
    N = G * (C / 6) ** (f["b"] / (f["a"] + f["b"]))
    return N, C / (6 * N)


def D_for(f, N, l):
    r = l - f["E"] - f["A"] / N ** f["a"]
    return (f["B"] / r) ** (1 / f["b"]) if r > 0 else float("inf")


def tsearch(g, lo, hi, n=300):
    for _ in range(n):
        m1, m2 = lo + (hi - lo) / 3, hi - (hi - lo) / 3
        if g(m1) < g(m2): hi = m2
        else: lo = m1
    return (lo + hi) / 2


def kaplan_N(C):
    return 1.3e9 * ((C / 2) / 8.64e19) ** 0.73


out = {}
CH = 5.76e23
for k, f in FITS.items():
    N, D = opt(f, CH)
    out[k] = {"a": f["b"] / (f["a"] + f["b"]), "N_at_chinchilla_budget": N, "D": D, "tpp": D / N}
out["hoffmann"]["tpp_at_3.8e25"] = opt(FITS["hoffmann"], 3.8e25)[1] / opt(FITS["hoffmann"], 3.8e25)[0]
bz = FITS["besiroglu"]
N0, D0 = opt(bz, CH); l0 = L(bz, N0, D0)
out["besiroglu"]["optimum_loss"] = l0
out["besiroglu"]["valleys"] = {f"{C:.2e}": {"N": opt(bz, C)[0], "D": opt(bz, C)[1], "tpp": opt(bz, C)[1] / opt(bz, C)[0]} for C in (1e21, CH, 3.8e25)}
out["gopher"] = {"N": 280e9, "D": CH / (6 * 280e9), "loss": L(bz, 280e9, CH / (6 * 280e9)), "above_opt": L(bz, 280e9, CH / (6 * 280e9)) / l0 - 1,
                 "six_ND_published_tokens": 6 * 280e9 * 300e9, "six_ND_vs_published": 6 * 280e9 * 300e9 / CH - 1,
                 "chinchilla_6ND_vs_gopher_6ND": (6 * 70e9 * 1.4e12) / (6 * 280e9 * 300e9) - 1}
kN = kaplan_N(CH)
out["kaplan"] = {"N_at_1e21": kaplan_N(1e21), "N_at_chinchilla": kN, "D_at_chinchilla": CH / (6 * kN),
                 "loss_above_opt": L(bz, kN, CH / (6 * kN)) / l0 - 1, "N_at_3.8e25": kaplan_N(3.8e25), "D_at_3.8e25": 3.8e25 / (6 * kaplan_N(3.8e25))}
# Llama 3.1 405B budget
C405 = 6 * 405.85e9 * 15.6e12
n619, d619 = opt(bz, 3.8e25)
out["llama405"] = {"six_ND": C405, "refit_N": n619, "refit_D": d619, "loss_405_vs_opt": L(bz, 405e9, 3.8e25 / (6 * 405e9)) / L(bz, n619, d619) - 1}
out["deepseek_v3"] = {"active": 6 * 37e9 * 14.8e12, "total": 6 * 671e9 * 14.8e12}
# over-training priced at Chinchilla's optimum loss under the refit
Nmin = (bz["A"] / (l0 - bz["E"])) ** (1 / bz["a"])
ot = {"N_min": Nmin}
for tpp in (100, 1868):
    x = tsearch(lambda lx: abs(D_for(bz, 10 ** lx, l0) / 10 ** lx - tpp), math.log10(Nmin * 1.0001), math.log10(N0))
    N = 10 ** x; D = D_for(bz, N, l0)
    ot[str(tpp)] = {"N": N, "D": D, "train_x": N * D / (N0 * D0), "serve_x": N / N0,
                    "breakeven_tokens": (6 * N * D - 6 * N0 * D0) / (2 * (N0 - N))}
out["overtrain_chinchilla_loss"] = ot
# Sardana et al.: a Chinchilla-optimal 13B quality, Hoffmann unrounded constants
hf = FITS["hoffmann"]
x13 = tsearch(lambda lx: abs(10 ** lx - 13e9), 9, 12)
# the compute-optimal 13B: find C with opt N = 13e9
lc = tsearch(lambda c: abs(opt(hf, 10 ** c)[0] - 13e9), 20, 26)
N13, D13 = opt(hf, 10 ** lc); l13 = L(hf, N13, D13)
sard = {"N": N13, "D": D13, "tpp": D13 / N13, "steps": []}
for dinf in (1e10, 1e11, 1e12, 2e12, 1e13):
    base = 6 * N13 * D13 + 2 * N13 * dinf
    g = lambda lx: 6 * 10 ** lx * D_for(hf, 10 ** lx, l13) + 2 * 10 ** lx * dinf
    lx = tsearch(g, 9, math.log10(N13 * 3))
    N = 10 ** lx; D = D_for(hf, N, l13)
    sard["steps"].append({"D_inf": dinf, "inference_share_kept": 2 * N13 * dinf / base, "N": N, "D": D, "tpp": D / N,
                          "saving": 1 - g(lx) / base, "saving_flops": base - g(lx)})
out["sardana_13B"] = sard
json.dump(out, open(os.path.join(HERE, "out/inherited.json"), "w"), indent=1)
print(json.dumps(out, indent=1)[:4000])
