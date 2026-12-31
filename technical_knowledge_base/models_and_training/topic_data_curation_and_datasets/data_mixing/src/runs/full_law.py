# Muennighoff et al. (arXiv 2305.16264), the full data-constrained law with the paper's fitted constants (eq. 17 and App. A):
# L = A / N'^a + B / D'^b + E, D' as in Reading section 4 (R_D* = 15.387756), and the same discount for weights:
# U_N = min(N_opt(U_D), N), the compute-optimal size for the unique tokens (eq. 15; about 0.051 weights per unique token here),
# N' = U_N + U_N * R_N* * (1 - exp(-R_N / R_N*)), R_N = N / U_N - 1, R_N* = 5.309743. sparrow: N = 60,060,800 weights.
# Predicted losses are on the paper's own scale (C4-trained models); only their ratios are compared with sparrow's C4 numbers.
import math
N = 60_060_800; RN = 5.309743; RD = 15.387756
A = math.exp(6.255414); B = math.exp(7.3049974); E = math.exp(0.6254804); al = be = 0.3526596
G = ((al * A) / (be * B)) ** (1 / (al + be))
def UN_of(UD): return min(((UD * G) ** (be / al)) * G, N)
def L(UD, D):
    UN = UN_of(UD); Rn = max(N / UN - 1, 0); Rd = max(D / UD - 1, 0)
    Np = UN + UN * RN * (1 - math.exp(-Rn / RN)); Dp = UD + UD * RD * (1 - math.exp(-Rd / RD))
    return A / Np ** al + B / Dp ** be + E, Np, UN
BUD = 159_973_376
arms = {"1 time": (BUD, BUD), "2 times": (79_987_233, BUD), "4 times": (39_993_870, BUD), "8 times": (19_996_954, BUD), "16 times": (10_000_997, BUD),
        "fresh 105.8M": (105_819_056, 105_819_056), "fresh 132.5M": (132_460_768, 132_460_768)}
res = {k: L(*v) for k, v in arms.items()}
print(f"weights per unique token at 10M: {UN_of(10e6) / 10e6:.3f}")
for k, (l, np_, un) in res.items(): print(f"{k}: predicted loss {l:.2f}, effective weights N' {np_ / 1e6:.1f}M (U_N {un / 1e6:.2f}M)")
obs = {"1 time": 1.3923, "2 times": 1.3902, "4 times": 1.4062, "8 times": 1.4653, "16 times": 1.7744, "fresh 105.8M": 1.4954, "fresh 132.5M": 1.4334}  # C4 bpb, data/l11_data.json
for a, b in (("2 times", "1 time"), ("4 times", "1 time"), ("8 times", "fresh 132.5M"), ("16 times", "fresh 105.8M")):
    print(f"{a} against {b}: full law predicts {100 * (res[a][0] / res[b][0] - 1):+.0f}%, sparrow's C4 shows {100 * (obs[a] / obs[b] - 1):+.1f}%")
