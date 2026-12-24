"""Lesson 18. Rank 1 skips one call. The next call of rank 1 answers rank 0's old one, and then rank 0 waits for a call that never comes.
The timeout is 5 seconds here (the default for gloo is 30 minutes), so the run ends by itself.

    sh ranks/run.sh ranks/hang.py
"""
import os, time
from datetime import timedelta
import torch
import torch.distributed as dist
import ptw

torch.set_num_threads(1)
say = lambda text: print(text + '\n', end='', flush=True)     # a whole line at once, so that two ranks do not mix
dist.init_process_group('gloo', timeout=timedelta(seconds=5))
rank = dist.get_rank()
for step in range(3):
    if rank == 1 and step == 1:
        say('rank 1: step 1 skipped')                        # for example: "this batch is empty, go on"
        continue
    slope = torch.tensor([10. * step + rank])                # step 2 on rank 0: 20, on rank 1: 21
    t0 = time.time()
    try:
        dist.all_reduce(slope)
    except RuntimeError as e:
        say(f'rank {rank}: step {step} waited {time.time() - t0:.1f} s, then {type(e).__name__}: {ptw.scrub(str(e)).splitlines()[0]}')
        break
    say(f'rank {rank}: step {step} the sum is {slope.item():.0f}')
if rank == 1:
    time.sleep(8)                                            # still alive, still busy: rank 0 cannot know
os._exit(0)                                                  # the group is broken: leave without the goodbye
