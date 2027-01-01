"""Two error bars for one score on the board of Terminal-Bench 4.1 (read 1 January 2027; 66 jobs, 5 tries each).
The board prints the share of tries passed (pass@1), pass@2 (the chance that at least one of two tries passes) and a bar. From the first two follows how much of the
spread is between repeats of one job and how much between jobs: with p the chance to pass a job, pass@1 = mean(p) and 1 - pass@2 = mean((1 - p)^2)."""
JOBS, TRIES = 66, 5
for name, passed, pass2, printed in (('Claude Opus 5.5', 217, .7409, 3.11), ('Claude Opus 5.6', 232, .75, 2.34), ('GPT-6.3 Astra', 225, .7197, 2.10)):
    p = passed / (JOBS * TRIES)
    within = pass2 - p                      # mean(p (1 - p)): a job's own luck from try to try
    between = p - within - p * p            # variance of p: easy and hard jobs
    same = 196 * (within / (JOBS * TRIES)) ** .5
    other = 196 * ((between + within / TRIES) / JOBS) ** .5
    print(f'{name}: {100 * p:.1f}%, same jobs again +-{same:.2f} (the board prints {printed:.2f}), other jobs +-{other:.1f}')
