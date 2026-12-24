"""The repairs of lesson 12 as changes of lines in code/job.py: what the page prints as before and after is what was run. source(names) gives the changed program, load(names) runs it as a module."""
import os, types
C = os.path.dirname(os.path.abspath(__file__)) + '/code'
JOB = open(C + '/job.py').read()
PAGE_BAD = '        page = torch.tensor([CHARS.index(c) for c in TEXT])\n        return page[i:i + 64], page[i + 1:i + 65]\n'
R = {
    'update': [(', foreach=False)', ')')],
    'load': [('class Windows', 'PAGE = torch.tensor([CHARS.index(c) for c in TEXT])\n\nclass Windows'), (PAGE_BAD, '        return PAGE[i:i + 64], PAGE[i + 1:i + 65]\n')],
    'item': [('losses.append(loss.item())', 'losses.append(loss.detach())')],
    'cpu': [('    right = scores.cpu().argmax(-1) == y.cpu()\n', '    right = scores.argmax(-1) == y\n')],
    # tried as well, not among the four
    'fused': [(', foreach=False)', ', fused=True)')],
    'nonblocking': [('return x.to(device), y.to(device)', 'return x.to(device, non_blocking=True), y.to(device, non_blocking=True)')],
    'pin': [('drop_last=True', 'drop_last=True, pin_memory=True')],
    'workers': [('drop_last=True', 'drop_last=True, num_workers=2, persistent_workers=True')],
}


def source(names):
    s = JOB
    for n in names:
        for a, b in R[n]:
            assert s.count(a) == 1, (n, a); s = s.replace(a, b)
    return s


def load(names=()):
    m = types.ModuleType('job'); m.__file__ = C + '/job.py'; exec(compile(source(names), 'job.py', 'exec'), m.__dict__); return m
