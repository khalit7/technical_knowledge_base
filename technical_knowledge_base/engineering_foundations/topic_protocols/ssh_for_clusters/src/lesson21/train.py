"""The stand-in for a training: one line per second, on the screen and in the file train.log."""
import sys, time
for step in range(1, int(sys.argv[1]) + 1 if len(sys.argv) > 1 else 601):
    with open('train.log', 'a') as f: f.write(f'step {step}\n')
    print('step', step, flush=True); time.sleep(1)
