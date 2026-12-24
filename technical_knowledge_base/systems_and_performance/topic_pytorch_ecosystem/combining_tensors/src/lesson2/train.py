"""Does training on the stretched loss repair a model, or harm it? A small network guesses the number of letters of eight words; all eight are in every step. CPU, torch 2.16.0; writes train.json.
  python -B lesson2/train.py"""
import json, os
os.environ['CUDA_VISIBLE_DEVICES'] = ''
import torch
torch.set_num_threads(4)
words = torch.arange(1., 9.); given = (words - 4.5).reshape(8, 1); D = {'torch': torch.__version__, 'steps': 10000, 'runs': []}
for stretched in (True, False):
    for seed in (0, 1, 2):
        torch.manual_seed(seed)
        net = torch.nn.Sequential(torch.nn.Linear(1, 32), torch.nn.Tanh(), torch.nn.Linear(32, 1)); opt = torch.optim.Adam(net.parameters(), lr=.002)
        truth = words.reshape(8, 1) if stretched else words
        for s in range(D['steps']):
            loss = ((net(given).squeeze(1) - truth) ** 2).mean(); opt.zero_grad(); loss.backward(); opt.step()
        with torch.no_grad(): g = net(given).squeeze(1)
        D['runs'].append({'stretched': stretched, 'seed': seed, 'loss': round(loss.item(), 4), 'guesses': [round(v, 3) for v in g.tolist()]}); print(D['runs'][-1])
json.dump(D, open(os.path.dirname(os.path.abspath(__file__)) + '/train.json', 'w'), indent=1)
