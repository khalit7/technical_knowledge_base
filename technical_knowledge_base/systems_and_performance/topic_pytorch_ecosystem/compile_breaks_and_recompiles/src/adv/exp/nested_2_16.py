"""The first training step on the CPU, whole model, per block and with nested_compile_region, on 2.16.0 (after the technical reviewer's n.py). usage: nested_2_16.py <whole|blocks|nested> <layers>, each in a fresh process with TORCHINDUCTOR_CACHE_DIR set to an empty folder; PYTHONPATH: src/model and src/world. Recorded once each in ../inputs/nested_2_16.json"""
import sys, time, torch, model as M
torch.set_num_threads(4); how, L = sys.argv[1], int(sys.argv[2]); m = M.make_model(M.GPTConfig(n_layer=L)); x, y = M.get_batch(M.GPTConfig())
if how == 'nested': M.Block.forward = torch.compiler.nested_compile_region(M.Block.forward)
if how == 'blocks': [b.compile() for b in m.blocks]; f = m
else: f = torch.compile(m)
o = torch.optim.AdamW(m.parameters(), lr=6e-4); t = time.time(); _, l = f(x, y); l.backward(); o.step(); print(how, L, round(time.time() - t, 1), 's')
