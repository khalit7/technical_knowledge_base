"""Exact M/D/1 waiting-time distribution (a finite sum, evaluated in high-precision decimals because its terms
alternate in sign and grow large):  P(Wq <= t) = (1 - rho) * sum_{k=0}^{floor(t/S)} (lam (k S - t))^k / k! * exp(-lam (k S - t)).
The p-quantile of the time in the system T = Wq + S is found by bisection. Checked against the Pollaczek-Khinchine
mean (by integrating the tail) and against a long simulation in l5_theory.py's self-check."""
from decimal import Decimal, getcontext
import math

getcontext().prec = 700


def cdf_wait(t, rho, S):
    if t < 0:
        return 0.0
    S, t, rho = Decimal(repr(S)), Decimal(repr(t)), Decimal(repr(rho))
    lam = rho / S
    s, k = Decimal(0), 0
    while k * S <= t:
        x = lam * (k * S - t)
        s += x ** k / math.factorial(k) * (-x).exp()
        k += 1
    return float((1 - rho) * s)


def q_system(rho, S, p=0.99):
    """p-quantile of the time in the system (wait + S) for M/D/1, in the unit of S."""
    lo, hi = 0.0, S * (10 + 60 / (1 - rho))
    for _ in range(50):
        m = (lo + hi) / 2
        if cdf_wait(m, rho, S) < p:
            lo = m
        else:
            hi = m
    return (lo + hi) / 2 + S


if __name__ == "__main__":
    S = 4.3923
    for r in (0.3, 0.5, 0.7, 0.8, 0.9, 0.95):
        print(r, round(q_system(r, S) + 0.45, 2))
