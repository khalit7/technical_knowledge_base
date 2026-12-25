"""walk.py: the checklist on the puzzle, without a compiler: explain on the model as it is, with the alarm taken out; then four steps, the number a float or a tensor, with the recompiles that PyTorch reports. Start it with TORCH_LOGS=recompiles."""
import sys, torch, watched
from model import Block, GPTConfig, get_batch, make_model
X, Y = get_batch(GPTConfig()); say = lambda n: print('EXPLAIN', n, (lambda r: (r.graph_count, r.graph_break_count))(torch._dynamo.explain(make_model())(X, Y)))
say('as it is'); import repaired; Block.fade = 1.0; say('alarm out')
for kind in ('float', 'tensor'):
    torch._dynamo.reset(); f = torch.compile(make_model(), backend='eager'); print('STEPS', kind, file=sys.stderr)
    for i in range(4):
        v = (i + 1) / 100; Block.fade = torch.tensor(v) if kind == 'tensor' else v; f(X, Y)
