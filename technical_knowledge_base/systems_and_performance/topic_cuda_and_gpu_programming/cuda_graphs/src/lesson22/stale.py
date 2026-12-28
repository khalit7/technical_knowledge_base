"""Lesson 22, section 6: the same trap in torch.compile(mode="reduce-overhead"): which kept losses raise an error? usage: stale.py train|eval"""
from writer import *
what = sys.argv[1]; torch.set_float32_matmul_precision('highest')


def read(v):
    try: return f'{float(v):.4f}'
    except RuntimeError as e: read.text = str(e).split('. ')[0]; return 'error '


read.text = ''
model = make_model(config, 'cuda'); opt = make_optimizer(model); fast = torch.compile(model, mode='reduce-overhead'); kept, right, scores = [], [], []
for i in range(12):
    x, y = get_batch(config, i, 'cuda')
    if what == 'train': loss = fast(x, y)[1]; loss.backward(); opt.step(); opt.zero_grad()
    else:
        with torch.no_grad(): loss = fast(x, y)[1]
    kept.append(loss); right.append(loss.item())
print(what, 'right', *[f'{r:.4f}' for r in right]); print(what, 'kept ', *[read(k) for k in kept]); print('error text |', read.text)
