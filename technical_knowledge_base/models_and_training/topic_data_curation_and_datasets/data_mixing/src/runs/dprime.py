# Muennighoff et al.'s effective data: what U unique tokens read E times are worth, in fresh tokens (section 4).
import math
RS = 15.387756                                   # R_D*, fitted (arXiv 2305.16264, App. A)

def dprime(U, E):
    R = E - 1                                    # repetitions: passes after the first
    return U + U * RS * (1 - math.exp(-R / RS))

for E in (1, 2, 4, 8, 16, 64):
    print(f"{E:>2} passes over U: worth {dprime(1, E):5.2f} U ({dprime(1, E) / E:.0%} of face value)")
