"""The wrong slope in two places of the small GPT: 600 steps on the book, validation loss, seeds 0 to 3, torch 2.16.0 on the CPU, one thread a process, four processes.
Also: how large the numbers are that enter the first norm (norm place only). Writes compare.json.   python -B compare.py   (about 15 minutes)"""
import json, os, shutil, subprocess, sys, tempfile
H = os.path.dirname(os.path.abspath(__file__)); T = os.path.normpath(H + '/../../..')
if len(sys.argv) == 1:
    tmp = tempfile.mkdtemp()
    for d in (f'{T}/a_small_gpt/src/lesson7/code', H + '/code'):
        for f in os.listdir(d):
            if f.endswith('.py'): shutil.copy(f'{d}/{f}', tmp)
    shutil.copy(f'{T}/src/world/book.txt', tmp); shutil.copy(f'{T}/src/model/data.txt', tmp + '/alice.txt'); shutil.copy(__file__, tmp + '/one.py')
    env = {**os.environ, 'OMP_NUM_THREADS': '1', 'CUDA_VISIBLE_DEVICES': ''}
    ps = [subprocess.Popen(['nice', '-n', '15', sys.executable, '-B', 'one.py', p, s], cwd=tmp, env=env, stdout=subprocess.PIPE, text=True) for p in ('relu', 'norm') for s in ('0,1', '2,3')]
    rows = [json.loads(l) for p in ps for l in p.communicate()[0].splitlines()]; assert len(rows) == 16
    json.dump(rows, open(H + '/compare.json', 'w'), indent=0); print(*rows, sep='\n'); sys.exit()
import torch, book, page, op_a, op_b; from small import small_gpt; from norm import norm_gpt
torch.set_num_threads(1); place = sys.argv[1]
for seed in map(int, sys.argv[2].split(',')):
    for name, square in (('right', op_a.square), ('wrong', op_b.square)):
        model = (small_gpt if place == 'relu' else norm_gpt)(square, 65, seed); opt = page.optimiser_for(model); gen = torch.Generator().manual_seed(seed); val, size = {0: round(book.evaluate(model), 4)}, {}
        if place == 'norm':
            for n, m in model.named_modules():
                if n in ('blocks.0.ln1', 'ln_f'): m.register_forward_hook(lambda m, i, o, n=n: size.setdefault(n, []).append(i[0].detach().square().mean().sqrt().item()))
        for step in range(600):
            loss = page.loss_of(model, *book.batch(gen)); loss.backward(); opt.step(); opt.zero_grad()
            if step + 1 in (100, 300, 600): val[step + 1] = round(book.evaluate(model), 4)
        print(json.dumps({'place': place, 'slope': name, 'seed': seed, 'validation': val, 'size': {n: [round(v[0], 4), round(v[-1], 4)] for n, v in size.items()}}), flush=True)
