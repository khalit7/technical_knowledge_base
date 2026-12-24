"""The C++ operator in the small GPT with the real compiler: slopes that are None, slopes that are all zero; and the cache on disk. Run by measure.py; prints one line of JSON. Every run is a process of its own.
python -B real.py kernel|fake|wrong|whole|plain prints one of them. Also the pieces when the GPT's loop over the blocks is written out."""
import json, os, shutil, subprocess, sys, tempfile
if len(sys.argv) == 1:
    R = {}
    def run(way, cache, **more):
        r = subprocess.run([sys.executable, '-B', 'real.py', way], capture_output=True, text=True, env={**os.environ, 'TORCHINDUCTOR_CACHE_DIR': cache, **more}); assert not r.returncode, r.stderr[-2000:]
        return json.loads(r.stdout.strip().split('\n')[-1])
    for way in ('plain', 'kernel', 'fake', 'whole'): R[way] = run(way, tempfile.mkdtemp())
    one = tempfile.mkdtemp(); R['same cache: fake, whole, whole without caches'] = [run('fake', one), run('whole', one), run('whole', one, TORCH_COMPILE_FORCE_DISABLE_CACHES='1')]
    R['same cache afterwards: whole; whole with the folder emptied; whole again'] = [run('whole', one)]; shutil.rmtree(one); os.makedirs(one); R['same cache afterwards: whole; whole with the folder emptied; whole again'] += [run('whole', one), run('whole', one)]
    def look(cache): # the program of the page, on the finished operator, with a cache that an older version has filled
        r = subprocess.run([sys.executable, '-B', 'look.py'], capture_output=True, text=True, env={**os.environ, 'TORCHINDUCTOR_CACHE_DIR': cache}); assert not r.returncode, r.stderr[-2000:]; return r.stdout.strip().split('\n')
    old = tempfile.mkdtemp(); run('fake', old); R['look after a version without a rule'] = look(old)
    old = tempfile.mkdtemp(); R['wrong rule'] = run('wrong', old); R['look after a version with half slopes'] = look(old)
    R['loop'], R['written out'] = run('loop', one), run('written out', one); print(json.dumps(R)); sys.exit()
import types, warnings, torch; from page import batch, loss_of; from small import small_gpt; way = sys.argv[1]
if way == 'whole': from whole_op import square
else:
    import own_cpp; square = own_cpp.plain.square_cpu if way == 'plain' else torch.ops.cpp.square
    if way in ('fake', 'wrong'): torch.library.register_fake('cpp::square')(torch.empty_like)
    if way == 'wrong': torch.library.register_autograd('cpp::square', lambda ctx, g: g * ctx.saved_tensors[0], setup_context=lambda ctx, inputs, output: ctx.save_for_backward(inputs[0]))
model = small_gpt(square)
if way in ('loop', 'written out'):
    def forward(self, x):
        h = self.tok(x) + self.pos(torch.arange(x.shape[1], device=x.device))
        h = self.blocks[0](h); h = self.blocks[1](h); h = self.blocks[2](h); h = self.blocks[3](h)
        return self.head(self.ln_f(h))
    if way == 'written out': model.forward = types.MethodType(forward, model)
    P = []; c = torch.compile(model, backend=lambda g, i: (P.append([getattr(n.target, '__name__', str(n.target)) for n in g.graph.nodes if n.op.startswith('call')]), g)[1]); loss_of(c, *batch(0)); print(json.dumps(P)); sys.exit()
with warnings.catch_warnings(record=True) as w:
    warnings.simplefilter('always'); loss = loss_of(torch.compile(model), *batch(0)); loss.backward()
g = {n: p.grad for n, p in model.named_parameters()}
print(json.dumps({'loss': round(loss.item(), 4), 'none': [n for n in g if g[n] is None], 'zero': [n for n in g if g[n] is not None and not g[n].any()], 'autograd warnings': sum('autograd kernel' in str(x.message) for x in w)}))
