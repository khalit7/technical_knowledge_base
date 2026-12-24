"""Lesson 5. A resumed run that forgets the optimiser's state, and one that forgets the random state."""
import copy
import torch
from stage4_loop import evaluate, new_run, run

torch.use_deterministic_algorithms(True)
model, opt, gen = new_run()
run(model, opt, gen, 500)
saved = copy.deepcopy({'model': model.state_dict(), 'opt': opt.state_dict(), 'gen': gen.get_state()})
straight = run(model, opt, gen, 500)


def resume(keep):
    model, opt, gen = new_run()
    model.load_state_dict(saved['model'])
    if 'opt' in keep:
        opt.load_state_dict(copy.deepcopy(saved['opt']))
    if 'gen' in keep:
        gen.set_state(saved['gen'])
    return run(model, opt, gen, 500), evaluate(model)


print('loss at step          500     501     502     509     599     999   validation   equal to the run without a stop')
print('without a stop    ', '  '.join(f'{straight[i]:.4f}' for i in (0, 1, 2, 9, 99, 499)), f'  {evaluate(model):.4f}')
for name, keep in (('everything saved', ('opt', 'gen')), ('no optimiser', ('gen',)), ('no random state', ('opt',))):
    losses, val = resume(keep)
    print(f'{name:18s}', '  '.join(f'{losses[i]:.4f}' for i in (0, 1, 2, 9, 99, 499)), f'  {val:.4f}        ', losses == straight)
    assert (losses == straight) == (len(keep) == 2)
