# in the box: a job that restarts beside a broken newest checkpoint keeps saving
import os, torch
from job_save import save, load_newest
os.makedirs('jobs')
for step in (200, 300): save({'w': torch.full((1000,), float(step))}, 'jobs', step)
os.truncate('jobs/step_000300.pt', 1000)
print('loaded', load_newest('jobs')[0], '->', sorted(os.listdir('jobs')))
for step in (250, 300, 400): save({'w': torch.zeros(1000)}, 'jobs', step); print('saved', step, '->', sorted(os.listdir('jobs')))
