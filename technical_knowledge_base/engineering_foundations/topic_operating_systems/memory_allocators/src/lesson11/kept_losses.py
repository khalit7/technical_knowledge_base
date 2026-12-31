"""Twenty losses kept in a list: how much memory they hold with and without backward(), and with .item() (CPU, PyTorch)."""
import sys, torch
def resident():
    return next(int(l.split()[1]) * 1024 / 1e6 for l in open('/proc/self/status') if l.startswith('VmRSS'))
torch.set_num_threads(1); torch.manual_seed(0)
m = torch.nn.Sequential(torch.nn.Linear(1000, 1000), torch.nn.ReLU(), torch.nn.Linear(1000, 1)); x = torch.randn(1000, 1000)
m(x).mean().backward(); start = resident(); kept = []
for i in range(20):
    if sys.argv[1] == 'no_grad':
        with torch.no_grad(): loss = m(x).mean()
    else: loss = m(x).mean()
    if sys.argv[1] == 'backward': loss.backward()
    kept.append(loss.item() if sys.argv[1] == 'item' else loss)
print(f'{sys.argv[1]:9} +{resident() - start:4.0f} MB')
