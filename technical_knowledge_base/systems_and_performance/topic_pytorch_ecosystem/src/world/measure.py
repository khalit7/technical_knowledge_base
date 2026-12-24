"""Runs the stages and records their numbers in runs/measured.json. CPU, 4 threads, about 2 minutes (most of it the GPT).     python measure.py"""
import json, math, os
import numpy as np
import torch
import ptw
torch.set_num_threads(4)
s0, s1, s2, s3, s4, s5, s6 = (ptw.stage(n) for n in ('stage0_numpy', 'stage1_tensors', 'stage2_autograd', 'stage3_module', 'stage4_loop', 'stage5_loader', 'stage6_gpt'))
r4 = lambda v: round(v, 4)
at = lambda losses, steps: {str(s): r4(losses[s]) for s in steps}
out = {'torch': torch.__version__, 'numpy': np.__version__, 'threads': 4}

# stages 0 to 3: the same losses
runs = {n: s.train()[1] for n, s in (('stage0', s0), ('stage1', s1), ('stage2', s2), ('stage3', s3))}
out['first page, table'] = {n: at(l, (0, 1, 10, 100, 200, 299)) for n, l in runs.items()}
out['first page, table']['parameters'] = 43 * 43


# NumPy by hand against PyTorch, one path: slopes and losses at every step
def compare(np_type, t_type):
    rng, table, gap_slope, gap_loss, largest = np.random.default_rng(0), np.zeros((43, 43), dtype=np_type), 0., 0., 0.
    other = torch.zeros(43, 43, dtype=t_type, requires_grad=True)
    for step in range(300):
        x, y = s0.batch(rng)
        loss, slope = s0.loss_and_slope(table, x, y)
        t_loss = s2.loss_of(other, torch.from_numpy(x), torch.from_numpy(y))
        t_loss.backward()
        gap_slope, gap_loss = max(gap_slope, np.abs(slope - other.grad.numpy()).max()), max(gap_loss, abs(float(loss) - t_loss.item()))
        largest = max(largest, np.abs(slope).max())
        table -= np_type(10) * slope.astype(np_type)
        with torch.no_grad():
            other -= 10 * other.grad
        other.grad = None
    return {'slope': float(f'{gap_slope:.1e}'), 'loss': float(f'{gap_loss:.1e}'), 'final table': float(f'{np.abs(table - other.detach().numpy()).max():.1e}'), 'largest slope': r4(float(largest))}


out['NumPy against PyTorch, largest difference in 300 steps'] = {'float64': compare(np.float64, torch.float64), 'float32': compare(np.float32, torch.float32)}


# the table without training: count the pairs
def counted(ids, V, extra):
    n = np.full((V, V), float(extra))
    np.add.at(n, (ids[:-1], ids[1:]), 1)
    return np.log(n / np.maximum(n.sum(1, keepdims=True), 1e-300) + (0 if extra else 1e-300))


def mean_loss(logp, ids):
    return r4(float(-logp[ids[:-1], ids[1:]].mean()))


first = s0.ids
tr, va = s4.train_ids.numpy(), s4.val_ids.numpy()
out['first page, counted table (the lowest loss a table can have on this text)'] = mean_loss(counted(first, 43, 0), first)
book_table = counted(tr, 65, 1)
out['book, counted table (from the training text, one added to each count)'] = {'training text': mean_loss(book_table, tr), 'validation text': mean_loss(book_table, va)}
text = ''.join(ptw.book())
out['texts'] = {'first page': {'characters': len(first), 'different': 43}, 'book': {'characters': len(text), 'different': len(s4.chars), 'training': len(tr), 'validation': len(va)}}

# stages 4 and 5
torch.use_deterministic_algorithms(True)
model, opt, gen = s4.new_run()
before = s4.evaluate(model)
losses = s4.run(model, opt, gen, 500)
at500 = s4.evaluate(model)
losses += s4.run(model, opt, gen, 500)
out['stage4'] = {'parameters': ptw.count_params(model), 'loss': at(losses, (0, 499, 500, 999)), 'validation': {'0': r4(before), '500': r4(at500), '1000': r4(s4.evaluate(model))}}
m5, l5 = s5.train()
out['stage5'] = {'loss': at(l5, (0, 499, 500, 999)), 'validation': {'1000': r4(s4.evaluate(m5))}, 'same losses as stage 4 to the last bit': l5 == losses}
torch.use_deterministic_algorithms(False)
two = [s4.new_run() for _ in range(2)]
gap = [s4.run(*r, 300) for r in two]
out['the same run twice, 4 threads, without use_deterministic_algorithms'] = {'equal': gap[0] == gap[1], 'first step whose loss differs': next((i for i, (a, b) in enumerate(zip(*gap)) if a != b), None), 'largest difference of the table': float(f'{(two[0][0].table - two[1][0].table).abs().max().item():.1e}')}

# stage 6
gpt, l6 = s6.first_page()
from model import GPTConfig, encode, STOI, make_optimizer
out['stage6, first page'] = {'parameters': ptw.count_params(gpt), 'bytes of the parameters': ptw.count_bytes(gpt.parameters()), 'loss': at(l6, (0, 1, 100, 200, 299))}
later = text[len(ptw.first_page()):]                                       # the pages after the first one, in windows whose characters are all known to it
windows = [later[i:i + 65] for i in range(0, 40000, 65)]
known = torch.tensor([encode(w) for w in windows if len(w) == 65 and all(c in STOI for c in w)])
page = torch.tensor([encode(ptw.first_page()[i:i + 65]) for i in range(0, 1329 - 65, 65)])
gpt.eval()
with torch.no_grad():
    out['stage6, first page']['after 300 steps'] = {'loss on the first page': r4(gpt(page[:, :-1], page[:, 1:].contiguous())[1].item()), 'loss on later pages': r4(gpt(known[:, :-1], known[:, 1:].contiguous())[1].item()), 'windows of later pages': len(known)}
g2, lb, val = s6.whole_book()
out['stage6, book'] = {'parameters': ptw.count_params(g2), 'loss': at(lb, (0, 1, 100, 300, 599)), 'mean training loss of the last 50 steps': r4(sum(lb[-50:]) / 50), 'validation': {str(k): r4(v) for k, v in val.items()}}

# counts of one step
table = torch.zeros(43, 43, requires_grad=True)
x, y = s1.batch(np.random.default_rng(0))
_, ops = ptw.count_ops(lambda: s2.loss_of(table, x, y))
_, ops_all = ptw.count_ops(lambda: s2.loss_of(table, x, y).backward())
out['operators, table model'] = {'forward': dict(ops), 'forward and backward': sum(ops_all.values())}
cfg = GPTConfig()
from model import get_batch, make_model, train_step
m = make_model(cfg); o = make_optimizer(m); b = get_batch(cfg, 0)
_, f = ptw.count_ops(lambda: m(*b))
_, t = ptw.count_ops(lambda: train_step(m, o, *b))
out['operators, small GPT'] = {'forward': sum(f.values()), 'one training step': sum(t.values()), 'forward, most frequent': dict(f.most_common(6))}
json.dump(out, open(os.path.join(ptw.HERE, 'runs/measured.json'), 'w'), indent=1)
print(json.dumps(out, indent=1))
