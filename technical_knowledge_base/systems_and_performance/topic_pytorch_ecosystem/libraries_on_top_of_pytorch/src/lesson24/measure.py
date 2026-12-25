"""Everything that lesson 24 prints or counts, on torch 2.16.0, on the CPU, 4 threads (2 for each of two processes). Writes l24.json.   python -B measure.py [folder]   (about 6 minutes)
Needs transformers, accelerate, lightning, peft, trl (versions are recorded). Every program in code/ runs as a file of its own, beside lesson 7's gpt.py, page.py and alice.txt; then exact.py (bit for bit), averages.py (which slopes each library hands on) and two.py (two processes).
defaults.py (60 trainings) and more.py are run apart and write defaults.json and more.json; titan.py runs torchtitan's own debug program on a card; its results were copied into titan.json."""
import json, os, re, shutil, subprocess, sys, tempfile
H = os.path.dirname(os.path.abspath(__file__)); T = os.path.normpath(H + '/../../..')
tmp = sys.argv[1] if sys.argv[1:] else tempfile.mkdtemp(); os.makedirs(tmp, exist_ok=True)
for d in (T + '/a_small_gpt/src/lesson7/code', H + '/code', H):
    for f in os.listdir(d):
        if f.endswith('.py'): shutil.copy(f'{d}/{f}', tmp)
shutil.copy(T + '/src/model/data.txt', tmp + '/alice.txt')
def program(name, *args, two=False):
    env = {**os.environ, 'CUDA_VISIBLE_DEVICES': '', 'OMP_NUM_THREADS': '2' if two else '4', 'HF_HUB_OFFLINE': '1', 'TOKENIZERS_PARALLELISM': 'false'}
    run = [sys.executable, '-B'] + (['-m', 'torch.distributed.run', '--nproc_per_node', '2', '--master_addr', '127.0.0.1', '--master_port', '29579'] if two else [])
    r = subprocess.run(run + [name + '.py', *args], capture_output=True, text=True, cwd=tmp, env=env)
    if r.returncode: sys.exit(name + ' failed\n' + r.stderr[-3000:])
    out = '\n'.join(l for l in r.stdout.rstrip('\n').split('\n') if not re.match(r"\{'(loss|train_runtime)'", l)).strip('\n')
    print(name, *args, '|', out[-170:].replace('\n', ' / '), flush=True); return out
P = {n: program(n) for n in ('mine', 'with_trainer', 'with_accelerate', 'with_lightning', 'received', 'clip_by_hand', 'pieces', 'settings', 'stored', 'lora', 'trl_defaults')}
def variant(name, new, changes, *args, two=False):
    t = open(f'{tmp}/{name}.py').read()
    for a, b in changes: assert t.count(a) == 1, a; t = t.replace(a, b)
    open(f'{tmp}/{new}.py', 'w').write(t); return program(new, *args, two=two)
P['with_trainer 0'] = variant('with_trainer', 'with_trainer_0', [('extra = {} ', 'extra = {"max_grad_norm": 0} ')])
for n in ('full', 'full_accelerate', 'full_trainer', 'full_lightning', 'count_accelerate'): P[n] = program(n, two=True)
P['full_lightning, its own clip'] = variant('full_lightning', 'full_lightning_own', [('def configure_gradient_clipping', 'def not_called'), ('accumulate_grad_batches=2,', 'accumulate_grad_batches=2, gradient_clip_val=1.0,')], two=True)
P['full_lightning, its own clip, 32 bits'] = variant('full_lightning_own', 'full_lightning_32', [('bf16-mixed', '32-true')], two=True)
P['full, 32 bits'] = variant('full', 'full_32', [('torch.autocast(device, torch.bfloat16)', 'nullcontext()')], two=True)
P['count_accelerate, flag left out'] = variant('count_accelerate', 'count_flag', [(', sync_with_dataloader=False', '')], two=True)
P['count_accelerate, processes left out'] = variant('count_accelerate', 'count_procs', [('N * accelerator.num_processes', 'N')], two=True)
more = ('DataLoader(unequal_windows(),', 'DataLoader(unequal_windows() + unequal_windows()[:4],'); left = ('# at the N-th piece\n', '# at the N-th piece\nleft = any(p.grad is not None and p.grad.any() for p in model.parameters())\naccelerator.print("slopes left:", left)\n')   # 3 pieces for each process
P['last group too short, with break'] = variant('count_accelerate', 'short_break', [more, left], two=True)
P['last group too short, no break'] = variant('count_accelerate', 'short_stay', [more, left, ('        break  ', '        pass  ')], two=True)
P['the count that the Trainer hands over'] = variant('count_trainer', 'count_seen', [('for kind in (NamedOnly, Counts, PlainMean):', 'for kind in (Counts,):'), ('        scores = self.gpt(input_ids).flatten(0, 1)', '        sys.stdout.write(f"count {num_items_in_batch}\\n"); sys.stdout.flush()\n        scores = self.gpt(input_ids).flatten(0, 1)')], '2', two=True)
P['count_lightning'] = program('count_lightning', two=True)
P['count_trainer, each process its own count'] = variant('count_trainer', 'count_own', [('max_grad_norm=0)', 'max_grad_norm=0,\n        average_tokens_across_devices=False)')], '2', two=True)
P['count_trainer 1 process'] = program('count_trainer', '4'); P['count_trainer'] = program('count_trainer', '2', two=True)
last = lambda s: json.loads(s.split('\n')[-1])
D = {'programs': P, 'exact': last(program('exact')), 'averages': last(program('averages')), 'two': last(program('two', two=True))}
D['versions'] = last(program('versions'))
s = json.dumps(D, indent=1); assert '/home/' not in s and tmp not in s and os.uname().nodename not in s; assert D['versions']['torch'].startswith('2.16.0'); open(H + '/l24.json', 'w').write(s)
