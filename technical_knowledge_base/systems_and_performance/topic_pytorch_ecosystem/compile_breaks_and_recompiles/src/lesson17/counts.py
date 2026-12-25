"""counts.py: the puzzle's model and its three repairs, counted without a compiler: for each of four steps, how many compiled graphs were written and how many were run in one forward pass. Also: 12 blocks,
a broken number in block 0 and the loss, set_stance as an alarm for recompiles. One JSON line."""
import contextlib, io, json, torch
import model as M
from model import GPTConfig, get_batch, make_model
X, Y = get_batch(GPTConfig()); w, r = [], []
def count(gm, ex):
    w.append(1)
    def run(*a): r.append(1); return gm(*a)
    return run
def body(alarms, number):
    def one(self, x):
        x = x + self.fade * self.attn(self.ln1(x)) if number else x + self.attn(self.ln1(x))
        if x.isnan().any(): print('a number is broken')
        return x + self.mlp(self.ln2(x))
    def none(self, x):
        x = x + self.fade * self.attn(self.ln1(x)) if number else x + self.attn(self.ln1(x))
        return x + self.mlp(self.ln2(x))
    return [none, one][alarms]
def go(alarms, number=None, layers=4):
    M.Block.forward = body(alarms, number); torch._dynamo.reset(); f = torch.compile(make_model(GPTConfig(n_layer=layers)), backend=count); out = []
    for i in range(4):
        v = (i + 1) / 100; M.Block.fade = torch.tensor(v) if number == 'tensor' else v; w.clear(); r.clear(); f(X, Y); out.append([len(w), len(r)])
    return out
R = {'both causes': go(1, 'float'), 'alarm taken out': go(0, 'float'), 'number as a tensor': go(1, 'tensor'), 'both repaired': go(0, 'tensor'), '12 blocks': go(1, layers=12)}
M.Block.forward = body(1, 'float'); M.Block.fade = 1.0; m = make_model(); m.blocks[0].mlp.fc.weight.data[0, 0] = float('nan'); s = io.StringIO()
with contextlib.redirect_stdout(s): R['a broken number in block 0'] = [str(m(X, Y)[1].item()), s.getvalue().count('broken')]
M.Block.forward = body(0, 'float'); torch._dynamo.reset(); f = torch.compile(make_model(), backend=count); f(X, Y); M.Block.fade = .5; f(X, Y); torch.compiler.set_stance('fail_on_recompile'); M.Block.fade = .7; f(X, Y); R['stance'] = ['fits']
try: f(X[:5], Y[:5])
except Exception as e: R['stance'].append(type(e).__name__ + ': ' + str(e))
print('JSON ' + json.dumps(R))
