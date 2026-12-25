"""Counts behind lesson 17's tables, no compiler involved unless named: where a break stands, the repairs, what is written to the screen by itself, the limit,
sizes, per block. Prints one JSON line."""
import contextlib, io, json, logging, torch
import model as M
from model import GPTConfig, get_batch, make_model
torch.set_num_threads(4); cfg = GPTConfig(); X, Y = get_batch(cfg); ORIG = M.Block.forward, M.GPT.forward; R = {}
lists, runs = [], []
def count(gm, ex):
    lists.append(sum(n.op in ('call_function', 'call_method') for n in gm.graph.nodes)); i = len(lists)
    def run(*a): runs.append(i); return gm(*a)
    return run
@contextlib.contextmanager
def recompiles():       # the logged reasons, one string for each reading again
    got = []; h = logging.Handler(); h.emit = lambda r: got.append(r.getMessage()); torch._logging.set_logs(recompiles=True); L = logging.getLogger('torch._dynamo.guards.__recompiles'); L.addHandler(h)
    try: yield got
    finally: L.removeHandler(h); torch._logging.set_logs()
def follow(fn, calls, **kw):    # for each call: lists written, lists run, error; and the reasons
    torch._dynamo.reset(); f = torch.compile(fn, backend=count, **kw); out = []
    with recompiles() as why, contextlib.redirect_stdout(io.StringIO()):
        for a in calls:
            lists.clear(); runs.clear(); err = ''
            try: f(*a)
            except Exception as e: err = type(e).__name__ + ': ' + str(e).split('\n')[0]
            out.append([list(lists), len(runs), err])
    return {'calls': out, 'why': [[l.strip() for l in w.split('\n') if '- ' in l][:1] for w in why]}
def patched(block=None, whole=None, **conf):
    M.Block.forward = block or ORIG[0]; M.GPT.forward = whole or ORIG[1]; old = {k: getattr(torch._dynamo.config, k) for k in conf}
    for k, v in conf.items(): setattr(torch._dynamo.config, k, v)
    r = follow(make_model(), [(X, Y)] * 2)
    torch._dynamo.reset(); 
    with contextlib.redirect_stdout(io.StringIO()):
        with torch.no_grad(): loss = make_model()(X, Y)[1].item()
        try: torch.compile(make_model(), backend='eager', fullgraph=True)(X, Y); full = ''
        except Exception as e: full = type(e).__name__ + ': ' + str(e).split('\n')[0]
    for k, v in old.items(): setattr(torch._dynamo.config, k, v)
    M.Block.forward, M.GPT.forward = ORIG; r['loss'] = loss; r['fullgraph'] = full; return r
# 1. the same alarm in three places
def in_block(self, x):
    x = x + self.attn(self.ln1(x))
    if x.isnan().any(): print('a number is broken')
    return x + self.mlp(self.ln2(x))
def after_loop(self, idx, targets=None):
    B, T = idx.shape
    x = self.tok(idx) + self.pos(torch.arange(T, device=idx.device))
    for blk in self.blocks: x = blk(x)
    if x.isnan().any(): print('a number is broken')
    logits = self.head(self.ln_f(x))
    return logits, torch.nn.functional.cross_entropy(logits.view(-1, logits.size(-1)), targets.view(-1))
R['places'] = {'nowhere': patched(), 'after the loop': patched(whole=after_loop), 'in the block': patched(in_block), 'in the block, nested_graph_breaks': patched(in_block, nested_graph_breaks=True)}
# 2. the repairs: the line before and after, in every block
import numpy
log = logging.getLogger('lesson17'); log.addHandler(logging.NullHandler()); log.propagate = False
def b_print(self, x):       # each line stands in the block itself: in a function of its own it would become a compiled piece of its own
    x = x + self.attn(self.ln1(x)); print('largest', x.max()); return x + self.mlp(self.ln2(x))
def b_print_item(self, x):
    x = x + self.attn(self.ln1(x)); print('largest', x.max().item()); return x + self.mlp(self.ln2(x))
def a_print(self, x):
    x = x + self.attn(self.ln1(x)); self.largest = x.max().detach(); return x + self.mlp(self.ln2(x))
def b_item(self, x):
    x = x + self.attn(self.ln1(x))
    if x.abs().max().item() > 100: x = x / 100
    return x + self.mlp(self.ln2(x))
def a_item(self, x):
    x = x + self.attn(self.ln1(x)); x = torch.where(x.abs().max() > 100, x / 100, x); return x + self.mlp(self.ln2(x))
def b_np(self, x):
    x = x + self.attn(self.ln1(x)); self.size = float(numpy.linalg.norm(x.detach().numpy())); return x + self.mlp(self.ln2(x))
def b_np0(self, x):
    x = x + self.attn(self.ln1(x)); self.size = numpy.linalg.norm(x.detach().numpy()); return x + self.mlp(self.ln2(x))
def a_np(self, x):
    x = x + self.attn(self.ln1(x)); self.size = torch.linalg.vector_norm(x); return x + self.mlp(self.ln2(x))
def b_shape(self, x):
    x = x + self.attn(self.ln1(x)); print(x.shape); return x + self.mlp(self.ln2(x))
def b_lib(self, x):
    x = x + self.attn(self.ln1(x)); log.warning('block done'); return x + self.mlp(self.ln2(x))
def a_same(self, x):
    x = x + self.attn(self.ln1(x)); return x + self.mlp(self.ln2(x))
R['repairs'] = {k: patched(f) for k, f in (('print', b_print), ('print of .item()', b_print_item), ('print, kept as a tensor', a_print), ('item and if', b_item), ('where', a_item), ('numpy', b_np), ('numpy without float', b_np0), ('numpy, in torch', a_np), ('print of a shape', b_shape), ('logging', b_lib), ('logging, taken out', a_same))}
# 2b. the loop rule: the four calls written out by hand; the rule switched off (a direct loop of 4 and of 8 rounds with a print in it)
def by_hand(self, idx, targets=None):
    B, T = idx.shape
    x = self.tok(idx) + self.pos(torch.arange(T, device=idx.device)); b0, b1, b2, b3 = self.blocks
    x = b0(x); x = b1(x); x = b2(x); x = b3(x); logits = self.head(self.ln_f(x))
    return logits, torch.nn.functional.cross_entropy(logits.view(-1, logits.size(-1)), targets.view(-1))
R['places']['in the block, calls by hand'] = patched(in_block, by_hand)
def loud(x, n):
    x = x + 1
    for _ in range(n): x = x * 2; print('.', end=''); x = x + 1
    return x * 3
from torch._dynamo.symbolic_convert import InstructionTranslatorBase as I
R['loop rule on'] = {n: follow(loud, [(torch.rand(3), n)] * 2) for n in (4, 8)}; old = I.maybe_has_backedge; I.maybe_has_backedge = lambda s: False; R['loop rule off'] = {n: follow(loud, [(torch.rand(3), n)] * 2) for n in (4, 8)}; I.maybe_has_backedge = old
M.Block.forward, M.GPT.forward = ORIG
# 3. sizes on the small GPT, each a copy of its own, so that only the size changes
def cut(b, t, mark=False):
    p = X[:b, :t].clone(), Y[:b, :t].clone()
    if mark: [torch._dynamo.mark_dynamic(z, 1, min=2, max=64) for z in p]
    return p
S = (64, 32, 48, 16, 1, 64); g = make_model()
R['windows'] = {'as it is': follow(g, [cut(8, t) for t in S]), 'dynamic=False': follow(g, [cut(8, t) for t in S], dynamic=False), 'dynamic=True': follow(g, [cut(8, t) for t in S], dynamic=True), 'marked': follow(g, [cut(8, t, True) for t in S])}
R['batches'] = follow(g, [cut(b, 64) for b in (8, 8, 8, 5) * 3]); R['batches, 1 left'] = follow(g, [cut(b, 64) for b in (8, 8, 8, 1) * 2]); R['both'] = follow(g, [cut(b, t) for b, t in ((8, 64), (8, 32), (5, 32), (5, 48), (3, 16), (8, 64))])
R['blocks'] = {}
for L in (4, 8):
    torch._dynamo.reset(); lists.clear(); runs.clear(); m = make_model(GPTConfig(n_layer=L)); [b.compile(backend=count) for b in m.blocks]; m(X, Y); R['blocks'][L] = [list(lists), len(runs)]
# 4. the limit
def sharper(x, n):
    for _ in range(n): x = x * x
    return x
x = torch.rand(3); R['after the limit'] = follow(sharper, [(x, n) for n in [*range(1, 11), 3, 8, 9]])
torch._dynamo.reset(); f = torch.compile(sharper, backend=count, fullgraph=True)
try: [f(x, n) for n in range(1, 11)]; R['limit, fullgraph'] = ''
except Exception as e: R['limit, fullgraph'] = type(e).__name__ + ': ' + str(e).split('\n')[0]
kinds = {'a float': lambda x, v: x * v, 'an int': lambda x, v: x * v, 'a string': lambda x, v: x * len(v)}
R['values'] = {'a float': follow(kinds['a float'], [(x, 1 + i / 4) for i in range(12)]), 'an int': follow(kinds['an int'], [(x, i + 2) for i in range(12)]), 'a string': follow(kinds['a string'], [(x, 'a' * (i + 2)) for i in range(12)])}
class C(torch.nn.Module):
    steps = 0
    def forward(self, x): self.steps += 1; return x * 2
class F(torch.nn.Module):
    fade = 1.0
    def forward(self, x): return x * self.fade
class B(torch.nn.Module):
    def __init__(s): super().__init__(); s.register_buffer('steps', torch.tensor(0))
    def forward(self, x): self.steps += 1; return x * 2
R['values']['an int kept in the module'] = follow(C(), [(x,)] * 12); R['values']['a counter kept as a tensor'] = follow(B(), [(x,)] * 12)
m = F()
torch._dynamo.reset(); f = torch.compile(m, backend=count); o = []
for i in range(12): m.fade = 1 + i / 4; lists.clear(); runs.clear(); f(x); o.append([list(lists), len(runs), ''])
R['values']['a float kept in the module'] = {'calls': o}
def tens(x, v): return x * v
R['values']['a tensor'] = follow(tens, [(x, torch.tensor(1 + i / 4)) for i in range(12)])
seen = []; calls = 0
def grows(x): seen.append(x.detach()); return x * 2
def outside(x):
    global calls
    calls += 1; return x * 2
R['values']['a list outside that grows'] = follow(grows, [(x,)] * 12); R['values']['a counter outside'] = follow(outside, [(x,)] * 12); assert len(seen) == calls == 12
torch._dynamo.config.allow_unspec_int_on_nn_module = True; R['values']['an int kept in the module, allowed to change'] = follow(C(), [(x,)] * 12); torch._dynamo.config.allow_unspec_int_on_nn_module = False
# 5. what a number is used for, in 12 calls
def rounds(x, n):
    for _ in range(n): x = x * 2
    return x
def branch(x, n): return x * 2 if n > 5 else x * 3
def fixed_rounds(x, n):
    for k in range(12): x = torch.where(k < n, x * 2, x)
    return x
def wl(x, n): return torch.while_loop(lambda i, x: i < n, lambda i, x: (i + 1, x * 2), (torch.tensor(0), x))[1]
N = range(1, 13); tn = [(x, torch.tensor(n)) for n in N]; assert all(torch.equal(rounds(x, n), g(x, torch.tensor(n))) for n in N for g in (fixed_rounds, wl))
R['use'] = {'power': follow(lambda x, n: x ** n, [(x, n) for n in range(2, 14)]), 'size': follow(lambda x, n: x.new_zeros(n) + 1, [(x, n) for n in range(2, 14)]), 'if': follow(branch, [(x, n) for n in range(2, 14)]), 'loop count': follow(rounds, [(x, n) for n in N]), 'loop count, dynamic=True': follow(rounds, [(x, n) for n in N], dynamic=True),
            'loop count, a tensor': follow(rounds, tn), 'loop count, a tensor, fullgraph': follow(rounds, tn[:2], fullgraph=True), 'fixed rounds with torch.where': follow(fixed_rounds, tn), 'torch.while_loop': follow(wl, tn), 'loop count, limit 12': follow(rounds, [(x, 1 + i % 12) for i in range(36)], recompile_limit=12)}
class L(torch.nn.Module):
    def forward(s, x): s.largest = x.max().detach(); return x * 2
R['self.largest'] = follow(L(), [(x + i,) for i in range(12)])
# 6. after the limit: is anything below still compiled?  7. the stance and the short batch; empty batches
class G(M.GPT):
    steps = 0
    def forward(s, i, t=None): s.steps += 1; return super().forward(i, t)
m = make_model(); m.__class__ = G; R['GPT with a counter'] = follow(m, [(X, Y)] * 13)
m = make_model(); m.__class__ = G; torch._dynamo.reset(); [b.compile(backend=count) for b in m.blocks]; f = torch.compile(m, backend=count); [f(X, Y) for _ in range(12)]; lists.clear(); runs.clear(); f(X, Y); R['GPT with a counter, blocks compiled themselves, call 13'] = [len(lists), len(runs)]
def stance(name, before, after):
    torch.compiler.set_stance('default'); torch._dynamo.reset(); f = torch.compile(make_model(), backend=count); o = []
    for k, b in enumerate((*before, *after)):
        if k == len(before): torch.compiler.set_stance(name)
        lists.clear(); runs.clear()
        try: f(*cut(b, 64)); o.append('R' if lists else '=' if runs else '-')
        except RuntimeError as e: o.append(type(e).__name__)
    torch.compiler.set_stance('default'); return o
R['stance'] = {'fail, set after three full batches': stance('fail_on_recompile', (8, 8, 8), (3,)), 'fail, set after the short batch': stance('fail_on_recompile', (8, 8, 3), (8, 3, 8, 3)), 'eager, set after three full batches': stance('eager_on_recompile', (8, 8, 8), (3, 8))}
R['empty'] = follow(make_model(), [cut(b, 64) for b in (8, 5, 0, 1, 8, 5)])
# 8. a NaN that comes once: is it still there later?
m = make_model(); o = torch.optim.AdamW(m.parameters(), lr=6e-4); ls = []
for i in range(6):
    h = m.blocks[0].register_forward_hook(lambda *a: a[2] * float('nan')) if i == 1 else None; l = m(X, Y)[1]; l.backward(); o.step(); o.zero_grad(); ls.append(str(l.item())); h and h.remove()
R['one NaN in step 2'] = ls
# 9. the rule for shapes, one change after the other; counters: a global that is only counted up, or also used; a module's number that is only written
def plain(x): return x * 3 + 1
z = lambda *s, **k: torch.ones(*s, **k)
R['shapes'] = follow(plain, [(a,) for a in (z(8, 64), z(8, 32), z(8, 48), z(5, 32), z(3, 16), z(7, 99), z(1, 16), z(8, 1), z(0, 16), z(4, 4, 4), z(8, 64, dtype=torch.float64), z(8, 64))])
k1 = 0; k2 = 0
def only_counts(x):
    global k1
    k1 += 1; return x * 2
def counts_and_uses(x):
    global k2
    k2 += 1; return x * k2
class Wr(torch.nn.Module):
    def forward(s, x): s.k = 5; return x * 2
R['counters'] = {'global, only counted': follow(only_counts, [(x,)] * 12), 'global, also used': follow(counts_and_uses, [(x,)] * 12), 'in the module, only written': follow(Wr(), [(x,)] * 12)}
# 10. the rule about a number taken out (.item(), float(), with an if on one or on both sides, an if on a tensor): compiled graphs written in each call; sizes: two at once, 1 first, a size that is asked about; the switch with steps = 0 in __init__
def o_item(x): return x / x.max().item()
def o_float(x): return x / float(x.max())
def o_if(x):
    if x.max().item() > 100: x = x / 100
    return x * 2
def o_alarm(x):
    if x.max() > 100: x = x / 100
    return x * 2
def asks(x): return x * 3 if x.shape[0] > 4 else x * 2
v = lambda *a: [(torch.tensor([1.0, float(k)]),) for k in a]; t = lambda *a: [(torch.ones(*k),) for k in a]
R['one rule'] = {'item': follow(o_item, v(2, 4, 8, 16)), 'float': follow(o_float, v(2, 4, 8, 16)), 'item and if, one side': follow(o_if, v(2, 4, 8, 16)), 'item and if, both sides': follow(o_if, v(2, 4, 8, 200, 400, 16, 300)), 'if on a tensor, one side': follow(o_alarm, v(2, 4, 8, 16))}
R['sizes, more'] = {'two at once': follow(plain, t((8, 64), (5, 32), (3, 16), (7, 64), (8, 3))), '1 first': follow(plain, t((8, 4), (1, 4), (8, 4), (5, 4), (6, 4), (1, 4))), 'asked about': follow(asks, t((8, 4), (7, 4), (6, 4), (3, 4), (2, 4), (9, 4)))}
class Init(torch.nn.Module):
    def __init__(s): super().__init__(); s.steps = 0
    def forward(s, x): s.steps += 1; return x * 2
torch._dynamo.config.allow_unspec_int_on_nn_module = True; R['the switch, steps in __init__'] = follow(Init(), [(x,)] * 12); torch._dynamo.config.allow_unspec_int_on_nn_module = False
# 11. numbers kept in a module: a whole number that is only calculated with, a float that is counted up; a range that comes in with another end
class Whole(torch.nn.Module):
    k = 1
    def forward(s, x): return x * s.k
class FloatUp(torch.nn.Module):
    def __init__(s): super().__init__(); s.n = 0.0
    def forward(s, x): s.n += 1.0; return x * 2
def over(x, r):
    for _ in r: x = x * 2
    return x
w = Whole(); torch._dynamo.reset(); fw = torch.compile(w, backend=count); o = []
for i in range(12): w.k = i + 2; lists.clear(); runs.clear(); fw(x); o.append([list(lists), len(runs), ''])
R['in a module'] = {'whole, only calculated with': {'calls': o}, 'float, counted up': follow(FloatUp(), [(x,)] * 12), 'a range': follow(over, [(x, range(i)) for i in range(1, 6)])}
print('JSON ' + json.dumps(R))
