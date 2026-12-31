import os, torch
from job_save import save
os.makedirs('runs')
for step in (200, 300, 100):
    try: save({'w': torch.zeros(10)}, 'runs', step); print('saved', step, '->', sorted(os.listdir('runs')))
    except RuntimeError as error: print('step', step, 'refused:', error, '->', sorted(os.listdir('runs')))
