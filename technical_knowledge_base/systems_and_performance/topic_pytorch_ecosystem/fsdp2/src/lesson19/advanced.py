"""The runs of the Advanced tab, on 4 ranks. Prints one line of JSON."""
from tools import *
import shutil, tempfile, time, warnings
import torch.distributed.checkpoint as dcp
from torch.distributed.checkpoint.state_dict import get_model_state_dict, get_state_dict, set_state_dict
D = {}; short = lambda c: ' '.join(('G' if k == 'gather' else 'R' if k == 'reduce' else 'A') + ('o' if b in (28160, 112640, 56320) else 'b') for k, b, _ in c)
def order(m, s=0): (_, l), a = calls(lambda: m(*share(s))); _, b = calls(l.backward); return {'forward': short(a), 'backward': short(b)}
m = split(make_model(cfg)); D['default'] = order(m); bl = list(m.blocks)
for i, b in enumerate(bl): b.set_modules_to_forward_prefetch(bl[i + 1:i + 3]); b.set_modules_to_backward_prefetch(list(reversed(bl[max(0, i - 2):i])))
seen = []; [b.attn.register_forward_pre_hook(lambda *_, i=i: seen.append(i)) for i, b in enumerate(bl)]
def gathered_when_running():
    out = []; hs = [b.attn.register_forward_pre_hook(lambda *_, i=i: out.append(len(FRW.stop()))) for i, b in enumerate(bl)]; global FRW; FRW = FRWindow().start(); m(*share(0))[1].backward(); [h.remove() for h in hs]; return out
D['two ahead'] = {**order(m), 'gathers issued when block i runs': gathered_when_running()}
m = split(make_model(cfg)); bl = list(m.blocks); D['default']['gathers issued when block i runs'] = gathered_when_running()
m = split(make_model(cfg), reshard_after_forward=2); m(*share(0))[1].backward(); m.zero_grad(); (_, l), a = calls(lambda: m(*share(0))); _, b = calls(l.backward); D['reshard_after_forward=2'] = {'forward': count(a), 'backward': count(b)}
two = init_device_mesh('cpu', (2, 2), mesh_dim_names=('replicate', 'shard')); m = split(make_model(cfg), mesh=two); o = make_optimizer(m); (_, l), a = calls(lambda: m(*share(0))); _, b = calls(l.backward); D['HSDP'] = {'calls': count(a + b), 'number': len(a + b), 'own bytes': sum(p.to_local().nbytes for p in m.parameters()), 'placements': str(m.tok.weight.placements), 'loss': mean(l)}
o.step(); o.zero_grad()
# checkpoints: from FSDP2 on 4 ranks to HSDP; async; safetensors
box = [tempfile.mkdtemp(dir=os.environ.get('DST_SCRATCH'))] if r == 0 else [None]; dist.broadcast_object_list(box); T = box[0]; m = split(make_model(cfg)); o = make_optimizer(m)
def train(s): l = m(*share(s))[1]; l.backward(); o.step(); o.zero_grad(); return mean(l)
train(0); a, b = get_state_dict(m, o); dcp.save({'model': a, 'optimiser': b}, checkpoint_id=T + '/a'); h = split(make_model(cfg), mesh=two); oh = make_optimizer(h); a, b = get_state_dict(h, oh); sd = {'model': a, 'optimiser': b}; dcp.load(sd, checkpoint_id=T + '/a'); set_state_dict(h, oh, model_state_dict=sd['model'], optim_state_dict=sd['optimiser'])
D['FSDP2 to HSDP, largest difference'] = max((whole(p) - whole(q)).abs().max().item() for p, q in zip(m.parameters(), h.parameters()))
own = dist.new_group(backend='gloo'); a, b = get_state_dict(m, o); t = dcp.async_save({'model': a, 'optimiser': b}, checkpoint_id=T + '/b', process_group=own); steps = 0
while steps < 50:                          # train on while it writes; all ranks stop together
    f = torch.tensor([int(t.done())]); dist.all_reduce(f, op=dist.ReduceOp.MIN)
    if f.item(): break
    train(1); steps += 1
D['async: steps done before it ended'] = steps
t.result(); D['async: ended'] = True
from torch.distributed.checkpoint import HuggingFaceStorageWriter
for name, drop in (('tied', ()), ('without head.weight', ('head.weight',))):
    s = {k: v for k, v in get_model_state_dict(m).items() if k not in drop}
    try: dcp.save(s, storage_writer=HuggingFaceStorageWriter(f'{T}/{len(drop)}', save_distributed=True, enable_consolidation=True)); D['safetensors, ' + name] = 'saved' 
    except dcp.CheckpointException as e: D['safetensors, ' + name] = 'refused: ' + ' '.join(str(next(iter(e.failures.values()))[0]).split())[:220]
if r == 0: D['safetensors files'] = {q: sorted((f, os.path.getsize(os.path.join(T, q, f))) for f in os.listdir(f'{T}/{q}') if os.path.isfile(os.path.join(T, q, f))) for q in ('0', '1') if os.path.isdir(f'{T}/{q}')}
# built without memory, then split, then filled
with torch.device('meta'): e = GPT(cfg)
split(e); D['meta'] = {'before': str(e.tok.weight.device)}; e.to_empty(device='cpu'); D['meta'].update({'after': str(e.tok.weight.device), 'own bytes': live_bytes_of(list(e.parameters())), 'still tied': e.head.weight is e.tok.weight})
oe = make_optimizer(e); a, b = get_state_dict(e, oe); sd = {'model': a, 'optimiser': b}; dcp.load(sd, checkpoint_id=T + '/a'); set_state_dict(e, oe, model_state_dict=sd['model'], optim_state_dict=sd['optimiser']); D['meta']['loss after loading, step 1'] = mean(e(*share(1))[1]); D['meta']['loss of the saved model'] = mean(h(*share(1))[1])
with warnings.catch_warnings(record=True) as W:
    warnings.simplefilter('always'); from torch.distributed.fsdp import FullyShardedDataParallel as FSDP1; from torch.distributed.fsdp.wrap import ModuleWrapPolicy; from model import Block
    q = FSDP1(make_model(cfg), auto_wrap_policy=ModuleWrapPolicy({Block}), device_id=torch.device('cpu'), use_orig_params=False); D['FSDP1'] = {'parameters it shows': len(list(q.parameters())), 'of the model': 52, 'loss': mean(q(*share(0))[1]), 'warnings': sorted({str(x.message)[:200] for x in W if 'FSDP' in str(x.message) or 'FullySharded' in str(x.message)})}
dist.barrier()
if r == 0: shutil.rmtree(T)
done(D)
