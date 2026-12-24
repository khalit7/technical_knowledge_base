"""Everything that lesson 23 prints or counts (its rough times: speed.py, by rough.py), on torch 2.16.0 and torchao 0.18.0 without a GPU. Writes l23.json.
usage: python -B measure.py <folder for the files that the programs write>
Every program in code/ is run as a file of its own, in that folder, with lesson 7's model on PYTHONPATH; what it prints is what the page shows."""
import json, os, re, shutil, subprocess, sys, zipfile
H = os.path.dirname(os.path.abspath(__file__)); TOPIC = os.path.normpath(H + '/../../..'); RUN = os.path.abspath(sys.argv[1]); os.makedirs(RUN, exist_ok=True); os.chdir(RUN)
shutil.copy(TOPIC + '/src/model/data.txt', 'alice.txt'); shutil.copy(TOPIC + '/src/world/book.txt', 'book.txt')
os.environ.update(CUDA_VISIBLE_DEVICES='', OMP_NUM_THREADS='4', PYTHONDONTWRITEBYTECODE='1', PYTHONPATH=f'{H}/code:{TOPIC}/a_small_gpt/src/lesson7/code'); os.environ.pop('AOTI_RUNTIME_CHECK_INPUTS', None)
os.environ['TORCHINDUCTOR_CACHE_DIR'] = RUN + '/compiled'; shutil.rmtree('compiled', ignore_errors=True)   # an old cache makes the packages a little larger: every compile adds its command to the kept C++ files
sys.path[:0] = os.environ['PYTHONPATH'].split(':')
def run(args, **kw): return subprocess.run([sys.executable, '-B'] + args, capture_output=True, text=True, cwd=RUN, **kw)
D = {'programs': {}, 'errors': {}}; STOP = {'run_exported': 'AssertionError', 'careful': 'GuardOnDataDependentSymNode'}
for f in 'train_gpt export_gpt run_exported careful repaired both_ways leak flexible package_gpt puzzle reads checked bad_inputs by_hand groups shrink ship'.split():
    if f == 'train_gpt' and os.path.exists('gpt.pt') and '--keep' in sys.argv: D['programs'][f] = json.load(open(H + '/l23.json'))['programs'][f]; continue
    r = run([f'{H}/code/{f}.py']); assert (r.returncode != 0) == (f in STOP), (f, r.stderr[-3000:]); out = r.stdout.rstrip('\n'); assert os.path.expanduser('~') not in out, f; D['programs'][f] = out
    if f in STOP: e = r.stderr; assert STOP[f] in e; e = e.replace(H + '/code/', '').replace(os.path.expanduser('~'), '~'); D['errors'][f] = e[e.rindex('\n' + re.search(r'(?m)^[\w.]*' + STOP[f], e).group()) + 1:].strip()
    print(f, 'ok', flush=True)

import torch, torchao, warnings; warnings.filterwarnings('ignore')
D.update(torch=torch.__version__, torchao=torchao.__version__, python=sys.version.split()[0])
ONE = '''
import os, sys, torch
if len(sys.argv) > 3: os.environ["AOTI_RUNTIME_CHECK_INPUTS"] = "1"
from trained import x, model, apart
from book import val_ids
r = torch._inductor.aoti_load_package(sys.argv[1]); T = {"32 places": x[:, :32].clone(), "3 texts, cut": val_ids[:512].view(8, 64)[:3], "3 texts": x[:3].clone(), "100 places": val_ids[:200].view(2, 100).clone(), "id 70": x.clone().fill_(70), "4 bytes": x.int(), "one text": x[:1].clone(), "slice": x[:3, :20], "every other text": x[::2]}
z = T[sys.argv[2]]; o = r(z); print("ok", tuple(o.shape), apart(o, model(z)) if o.shape[:2] == z.shape else None)
'''
def one(package, name, check=()):   # in its own process: some inputs end it
    r = run(['-c', ONE, package, name, *check]); w = re.search(r"what\(\):\s*(.*)|RuntimeError: (.*)", r.stderr); return [r.returncode, r.stdout.strip(), (w.group(1) or w.group(2)) if w else '']
import resource; resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
from trained import apart, model, x, y; from page import loss_of; from book import evaluate, val_ids, chars; from gpt import GPT; from torch.export import Dim
fixed = torch.export.load('exported.pt2'); torch._inductor.aoti_compile_and_package(fixed, package_path=RUN + '/fixed.pt2')
D['fixed package'] = {n: one('fixed.pt2', n) for n in ('32 places', '3 texts', '3 texts, cut')}; D['fixed package, checked'] = {n: one('fixed.pt2', n, '1') for n in ('32 places', '3 texts', '3 texts, cut')}
D['package'] = {n: one('package.pt2', n) for n in ('100 places', 'id 70', '4 bytes', 'one text', 'slice', 'every other text')}; D['package, checked'] = {n: one('package.pt2', n, '1') for n in ('100 places', 'id 70', '4 bytes', 'one text')}
r = run(['-c', 'import os, torch\nfrom trained import x\nr = torch._inductor.aoti_load_package("package.pt2"); r(x); os.environ["AOTI_RUNTIME_CHECK_INPUTS"] = "1"; print(tuple(r(x.t().contiguous().t()).shape))\nlater = torch._inductor.aoti_load_package("package.pt2")\ntry: later(x.t().contiguous().t()); print("answers")\nexcept RuntimeError: print("refused")']); D['checked too late'] = r.stdout.split('\n')[:2]
# below the limits: what the exported program accepts; and no limits named
D['below the limits'] = {}
for low, places in ((1, 0), (2, 1), (3, 2)):
    m = torch.export.export(model, (x,), dynamic_shapes=({0: Dim('texts', min=1, max=64), 1: Dim('places', min=low, max=64)},)).module()
    try: D['below the limits'][f'min {low}, {places} places'] = str(tuple(m(x[:, :places].clone()).shape))
    except Exception as e: D['below the limits'][f'min {low}, {places} places'] = str(e)
free = torch.export.export(model, (x,), dynamic_shapes=({0: Dim('texts'), 1: Dim('places')},)); D['no limits'] = [str(v) for v in free.range_constraints.values()]
try: free.module()(torch.zeros(2, 100, dtype=torch.long))
except Exception as e: D['no limits'].append(f'{type(e).__name__}: {e}')
# an exported program can be trained
with torch.enable_grad():
    m = torch.export.load('exported.pt2').module(); [p.requires_grad_() for p in m.parameters()]; loss_of(m, x, y).backward(); D['slopes in the exported program'] = len({id(p) for p in m.parameters() if p.grad is not None and p.grad.abs().sum() > 0})
# lesson 9's way of counting: every operation that arrives below autograd
from torch.utils._python_dispatch import TorchDispatchMode
class Count(TorchDispatchMode):
    def __init__(self): super().__init__(); self.n = {}
    def __torch_dispatch__(self, f, types, args=(), kwargs=None): self.n[str(f)] = self.n.get(str(f), 0) + 1; return f(*args, **(kwargs or {}))
with torch.enable_grad(), Count() as c: model(x)
D['arriving below autograd'] = [sum(c.n.values()), c.n]
# another processor: what each variable changes (counted: lines of machine code with a 512-bit register)
def wide(env):
    r = run(['-c', 'import os, torch\ntorch._inductor.aoti_compile_and_package(torch.export.load("flexible.pt2"), package_path=os.path.abspath("other.pt2"))'], env={**os.environ, **env, 'TORCHINDUCTOR_CACHE_DIR': RUN + '/compiled_other'}); assert r.returncode == 0, r.stderr[-800:]
    shutil.rmtree('compiled_other', ignore_errors=True); z = zipfile.ZipFile('other.pt2'); so = next(n for n in z.namelist() if n.endswith('.so')); open('other.so', 'wb').write(z.read(so)); return subprocess.run('objdump -d other.so | grep -c zmm', shell=True, capture_output=True, text=True).stdout.strip()
D['512-bit lines'] = {'default': wide({}), 'CPP_MARCH': wide({'TORCHINDUCTOR_CPP_MARCH': 'x86-64-v3'}), 'both': wide({'TORCHINDUCTOR_CPP_MARCH': 'x86-64-v3', 'ATEN_CPU_CAPABILITY': 'avx2'})}
# export: what it writes down
nodes = [n for n in fixed.graph.nodes if n.op == 'call_function']; D['operators'] = len(nodes); D['lines'] = [str(n.target) for n in nodes]; D['linears'] = sum('linear' in str(n.target) for n in nodes); D['parameter inputs'] = sum(s.kind.name == 'PARAMETER' for s in fixed.graph_signature.input_specs); D['decomposed'] = sum(n.op == 'call_function' for n in fixed.run_decompositions().graph.nodes)
D['turned, exported program'] = apart(torch.export.load('flexible.pt2').module()(x.t().contiguous().t()), model(x))
class Careful(GPT):
    def forward(self, x):
        if x.max() >= 65: raise ValueError('no such character')
        return super().forward(x)
m = Careful(V=65).eval(); e = torch._dynamo.explain(m)(x); D['careful, compiled'] = [tuple(torch.compile(m)(x).shape), e.graph_count, e.graph_break_count]
drop = torch.nn.Dropout(0.5); a = torch.ones(1000); D['dropout'] = {k: int((torch.export.export(drop.train(k == 'train'), (a,)).module()(a) == 0).sum()) for k in ('train', 'eval')}
try: fixed.module().eval()
except NotImplementedError as e: D['program.eval()'] = str(e)
D['wrong range'] = {}; wide = torch.export.export(model, (x,), dynamic_shapes=({0: Dim('texts', min=1, max=64), 1: Dim('places', min=1, max=128)},)).module()
try: wide(torch.zeros(2, 100, dtype=torch.long))
except Exception as e: D['wrong range'] = [type(e).__name__, str(e)]
auto = torch.export.export(model, (x,), dynamic_shapes=({0: Dim.AUTO, 1: Dim.AUTO},)); D['auto'] = [str(v) for v in auto.range_constraints.values()]
class Shape(torch.nn.Module):
    def forward(self, x):
        said.append(1); print('from Python'); return x + 1 if x.shape[1] > 32 else x - 1
said = []; z = torch.zeros(8, 64); r = torch.export.export(Shape(), (z,)).module(); D['if on a shape'] = [r(z)[0, 0].item(), r(z)[0, 0].item(), len(said)]
class Eight(torch.nn.Module):
    def forward(self, x): return x.reshape(8, -1)
def refused(m, sizes):
    try: torch.export.export(m, (z,), dynamic_shapes=(sizes,)); return None
    except Exception as e: return str(e)
D['if on a shape, open'] = refused(Shape(), {1: Dim('p', min=1, max=64)}); D['reshape to 8, open'] = refused(Eight(), {0: Dim('texts', min=1, max=64)}); D['torch.jit'] = [n for n in ('script', 'trace', 'load', 'save') if hasattr(torch.jit, n)]
# files
D['bytes'] = {f: os.path.getsize(f) for f in ('gpt.pt', 'exported.pt2', 'leak.pt2', 'flexible.pt2', 'package.pt2')}; D['numbers'] = sum(p.numel() for p in model.parameters())
D['in the package'] = {os.path.basename(i.filename).split('.', 1)[-1]: i.file_size for i in zipfile.ZipFile('package.pt2').infolist() if i.file_size > 10000}
z = zipfile.ZipFile('package.pt2'); so = next(n for n in z.namelist() if n.endswith('.so')); open('whole.so', 'wb').write(z.read(so)); subprocess.run(['strip', '-g', '-o', 'bare.so', 'whole.so'], check=True); D['library'] = {'whole': os.path.getsize('whole.so'), 'without debug information': os.path.getsize('bare.so'), 'the rest of the package': os.path.getsize('package.pt2') - os.path.getsize('whole.so')}
home = os.path.expanduser('~').encode(); D['holds the path of the code'] = {f: any(home in zipfile.ZipFile(f).read(n) for n in zipfile.ZipFile(f).namelist()) for f in ('gpt.pt', 'exported.pt2', 'package.pt2')}
D['largest score'] = model(x).abs().max().item(); D['ln 65'] = torch.tensor(65.).log().item()
# smaller numbers
import copy; from shrink import eight, four, in_blocks, real_bytes; from torchao.quantization import quantize_, Int8WeightOnlyConfig, IntxWeightOnlyConfig, Int4WeightOnlyConfig, Int8DynamicActivationInt8WeightConfig; from torchao.quantization.granularity import PerGroup; from torchao.prototype.quantization.int4 import PrototypeInt4WeightOnlyConfig
def shrunk(config, f=in_blocks): m = copy.deepcopy(model); quantize_(m, config, f); return m
def row(m): s = m(x); return {'bytes': real_bytes(m), 'loss': evaluate(m), 'apart': apart(s, model(x)), 'same first choice': int((s.argmax(-1) == model(x).argmax(-1)).sum()), 'of': x.numel()}
D['small'] = {'float32': row(model), '8 bits': row(eight), '4 bits, 32': row(four), '4 bits, 64': row(shrunk(PrototypeInt4WeightOnlyConfig(group_size=64))), '4 bits, 128': row(shrunk(PrototypeInt4WeightOnlyConfig(group_size=128))), '8 bits, input too': row(shrunk(Int8DynamicActivationInt8WeightConfig())), '4 bits in a byte': row(shrunk(IntxWeightOnlyConfig(torch.int4, granularity=PerGroup(32)))), '2 bits in a byte': row(shrunk(IntxWeightOnlyConfig(torch.int2, granularity=PerGroup(32))))}
d = (four(x) - model(x)).abs(); D['how far, 4 bits'] = {'scores': d.numel(), 'largest': d.max().item(), 'mean': d.mean().item()}
X, Y = val_ids[:14272].view(-1, 64), val_ids[1:14273].view(-1, 64); each = lambda m: torch.nn.functional.cross_entropy(m(X).reshape(-1, 65), Y.reshape(-1), reduction='none'); d = each(four) - each(model); D['how far, 4 bits'].update({'places': d.numel(), 'better': (d < 0).float().mean().item(), 'worse': (d > 0).float().mean().item(), 'mean change of the loss': d.mean().item()})
g = torch.zeros(16, 32); g[:, :4] = torch.tensor([-.1, 0, .137, .2]); l = torch.nn.Linear(32, 16, bias=False); l.weight = torch.nn.Parameter(g); quantize_(l, PrototypeInt4WeightOnlyConfig(group_size=32)); w = l.weight; D['zero point by hand'] = {'scale and zero': w.scale_and_zero.reshape(-1, 2)[0].tolist(), 'back': l(torch.eye(32))[:4, 0].tolist()}; D['8 bits, zero points'] = eight.blocks[0].mlp.fc.weight.zero_point.unique().tolist()
q = lambda m, name, c: isinstance(m, torch.nn.Linear); t = shrunk(Int8WeightOnlyConfig(), lambda m, n: isinstance(m, torch.nn.Linear)); D['small']['8 bits, last layer too'] = row(t); D['tie'] = [model.head.weight is model.tok.weight, t.head.weight is t.tok.weight, t.tok.weight.nbytes, t.head.weight.qdata.nbytes]
try: shrunk(Int4WeightOnlyConfig())
except ImportError as e: D['Int4WeightOnlyConfig'] = str(e)
D['kept'] = sum(p.nbytes for p in model.parameters()) - 4 * (n := sum(l.weight.numel() for k, l in model.named_modules() if isinstance(l, torch.nn.Linear) and k != 'head')); D['in the blocks'] = n; D['rows'] = sum(l.weight.shape[0] for k, l in model.named_modules() if isinstance(l, torch.nn.Linear) and k != 'head')
w = four.blocks[0].mlp.fc.weight; D['4 bits, inside'] = [type(w).__name__, {k: [str(getattr(w, k).dtype), list(getattr(w, k).shape), getattr(w, k).nbytes] for k in w.__tensor_flatten__()[0]}, w.shape.numel()]; f32 = model.blocks[0].mlp.fc.weight[:, :32]; s, z0 = w.scale_and_zero[0].unbind(-1); lo, hi = f32.amin(1).clamp(max=0), f32.amax(1).clamp(min=0); D['4 bits, rule'] = [torch.equal(s, (hi - lo) / 15) or (s - (hi - lo) / 15).abs().max().item(), (z0 - (lo + 8 * s)).abs().max().item()]
sizes = ({0: Dim('texts', min=1, max=64), 1: Dim('places', min=1, max=64)},); D['shipped'] = {}
for name, m in (('8 bits', eight), ('4 bits', four)):
    ep = torch.export.export(m, (x,), dynamic_shapes=sizes); torch.export.save(ep, 'small.pt2'); p = torch._inductor.aoti_compile_and_package(ep, package_path=RUN + '/small_package.pt2'); D['shipped'][name] = {'program apart': apart(ep.module()(x), m(x)), 'package apart': apart(torch._inductor.aoti_load_package(p)(x), m(x)), 'program bytes': os.path.getsize('small.pt2'), 'package bytes': os.path.getsize(p)}
    for what, load in (('program', 'torch.export.load("small.pt2").module()'), ('package', 'torch._inductor.aoti_load_package("small_package.pt2")')):
        r = run(['-c', f'import sys, torch\nr = {load}\nprint(tuple(r((torch.arange(512) % 65).view(8, 64)).shape), "torchao" in sys.modules, "gpt" in sys.modules)'], env={**os.environ, 'PYTHONPATH': ''}); D['shipped'][name][what + ' alone'] = r.stdout.strip() or r.stderr[-300:]
# torch.compile and the turned table: how often it reads the model, and what comes out
import torch._dynamo; seen = []
def back(gm, args): seen.append(1); return torch._inductor.compile(gm, args)
c = torch.compile(model, backend=back); c(x); n1 = len(seen); D['torch.compile, turned'] = [n1, len(seen), 0]; s = c(x.t().contiguous().t()); D['torch.compile, turned'] = [n1, len(seen), apart(s, model(x))]
# which loader takes which file
D['loaders'] = [run(['-c', f'import torch\ntorch.{l}("{f}")']).returncode for l, f in (('export.load', 'package.pt2'), ('_inductor.aoti_load_package', 'exported.pt2'))]
# an empty text at the shipped package, whose lower limit is not checked; a wrong id at a package for one thread
D['shipped package, checked, empty text'] = run(['-c', 'import os\nos.environ["AOTI_RUNTIME_CHECK_INPUTS"] = "1"\nimport torch\nfrom trained import x\ntorch._inductor.aoti_load_package("shipped.pt2")(x[:, :0].clone())']).returncode
D['one thread, id 70'] = run(['-c', 'import os, torch\nfrom trained import x\ntorch.set_num_threads(1)\ntorch._inductor.aoti_compile_and_package(torch.export.load("flexible.pt2"), package_path=os.path.abspath("one.pt2"))\ntry: torch._inductor.aoti_load_package("one.pt2")(x.clone().fill_(70))\nexcept RuntimeError as e: print("caught:", str(e).splitlines()[0])']).stdout.strip()
# without Python at all
S = os.path.dirname(torch.__file__); subprocess.run(f'g++ -O1 -std=c++20 {H}/code/runner.cpp -o runner -I{S}/include -I{S}/include/torch/csrc/api/include -L{S}/lib -Wl,--no-as-needed -ltorch -ltorch_cpu -lc10 -Wl,-rpath,{S}/lib', shell=True, check=True, capture_output=True)
D['runner'] = [subprocess.run('./runner', capture_output=True, text=True).stdout.strip(), 'libpython' in subprocess.run(['ldd', 'runner'], capture_output=True, text=True).stdout, torch._inductor.aoti_load_package('package.pt2')((torch.arange(512) % 65).view(8, 64))[0, 0, 0].item()]
json.dump(D, open(H + '/l23.json', 'w'), indent=1); print(json.dumps({k: v for k, v in D.items() if k != 'programs'}, indent=0))
