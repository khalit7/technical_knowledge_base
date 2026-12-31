import os, torch
from job_save import save, load_newest

os.makedirs('ckpts', exist_ok=True)
state = {'weights': torch.zeros(250_000)}
for step in (100, 200, 300):
    state['weights'].fill_(step)
    save(state, 'ckpts', step)
print(sorted(os.listdir('ckpts')))
os.truncate('ckpts/step_000300.pt', 400_000)     # as if the newest one were damaged
name, state = load_newest('ckpts')
print('continue from', name, 'with weights', float(state['weights'][0]))
