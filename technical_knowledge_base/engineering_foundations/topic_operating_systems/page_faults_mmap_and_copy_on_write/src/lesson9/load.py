import sys, torch

def memory():
    lines = dict(line.split(':') for line in open('/proc/self/status'))
    return [int(lines[name].split()[0]) * 1024 / 1e6 for name in ('RssAnon', 'RssFile')]

def report(what):
    own, file = (now - then for now, then in zip(memory(), start))
    print(f'{what:20} its own {own:4.0f} MB    pages of files {file:4.0f} MB')

start = memory()
weights = torch.load('ckpt.pt', mmap=(sys.argv[1] == 'map'))
report('loaded')
weights['layer 0'].sum();              report('layer 0 used')
for w in weights.values(): w.sum()
report('all four used')
weights['layer 1'] += 1;               report('layer 1 changed')
