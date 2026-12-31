import sys, time, torch
from concurrent.futures import ThreadPoolExecutor
from job_save import save

way = sys.argv[1]                          # 'wait', 'no copy' or 'copy'
layers = {f'layer {i}': torch.zeros(250_000) for i in range(10)}
saver = ThreadPoolExecutor(max_workers=1)  # one thread that saves
running = None
slowest = 0
steps_during = 0

for step in range(1, 301):
    begin = time.perf_counter()
    for weights in layers.values():        # the "training": every weight becomes the step's number
        weights.fill_(step)
        time.sleep(0.001)
    if step == 100:
        if way == 'wait':
            save(layers, '.', step)
        else:
            if running:
                # wait for the save before; raises its error
                running.result()
            state = layers if way == 'no copy' else {k: w.clone() for k, w in layers.items()}
            running = saver.submit(save, state, '.', step)
    slowest = max(slowest, time.perf_counter() - begin)
    if running and not running.done():
        steps_during += 1
if running:
    running.result()
print(f'{way}: slowest step {slowest:.3f} s, steps finished during the save: {steps_during}')
numbers = torch.stack(list(torch.load('step_000100.pt').values())).unique()
print('   numbers in the file:', numbers.tolist())
