"""Older statements of the Advanced tab and of section 6, run again on 2.16.0. Four ranks: memory with reshard_after_forward. Two ranks: CPUOffloadPolicy without a card; what dcp.load fills. Prints one line of JSON."""
from tools import *
import torch.distributed.checkpoint as dcp
from torch.distributed.checkpoint.state_dict import get_model_state_dict, get_state_dict, set_state_dict
from torch.distributed.fsdp import CPUOffloadPolicy
D = {}
if w == 4:
    for k in (True, 2):
        m = split(make_model(cfg), reshard_after_forward=k); o = make_optimizer(m)
        def step(s): m(*get_batch(cfg, s * w + r))[1].backward(); o.step(); o.zero_grad()
        for s in range(3): step(s)
        D[f'highest above the kept parts, {k}'] = profile_memory(lambda: step(3))[1]['peak_delta']
else:
    def one(m, o, s): l = m(*share(s))[1]; l.backward(); o.step(); o.zero_grad(); return round(mean(l), 6)
    for name, k in (('plain', {}), ('offload', {'offload_policy': CPUOffloadPolicy()}), ('offload, not pinned', {'offload_policy': CPUOffloadPolicy(pin_memory=False)})):
        try: m = split(make_model(cfg), **k); o = make_optimizer(m); D[name] = [one(m, o, s) for s in range(3)]
        except Exception as e: D[name] = str(e)[:120]
    folder = [os.environ['DST_SCRATCH'] + '/again']; m = split(make_model(cfg)); o = make_optimizer(m); [one(m, o, s) for s in (0, 1)]; n, q = get_state_dict(m, o); dcp.save({'model': n, 'optimiser': q}, checkpoint_id=folder[0]); D['going on'] = [one(m, o, s) for s in (2, 3)]
    m = split(make_model(cfg)); o = make_optimizer(m)
    for g in o.param_groups: g['lr'] = 1e-3
    p = m.blocks[0].mlp.fc.weight; before = p.to_local().clone(); D['new AdamW, entries'] = len(o.state); n, q = get_state_dict(m, o); D['after get_state_dict'] = {'entries': len(o.state), 'parameters moved': not torch.equal(before, p.to_local()), 'step': o.state[p]['step'].item(), 'largest mean': o.state[p]['exp_avg'].to_local().abs().max().item()}
    at = o.state[p]['exp_avg'].to_local().data_ptr(); sd = {'model': n, 'optimiser': q}; dcp.load(sd, checkpoint_id=folder[0]); D['after load'] = {'same memory': at == o.state[p]['exp_avg'].to_local().data_ptr(), 'step': o.state[p]['step'].item(), 'step size': o.param_groups[0]['lr']}
    set_state_dict(m, o, model_state_dict=sd['model'], optim_state_dict=sd['optimiser']); D['after set_state_dict, step size'] = o.param_groups[0]['lr']; D['steps 2, 3'] = [one(m, o, s) for s in (2, 3)]
    m = split(make_model(cfg)); o = make_optimizer(m)
    for g in o.param_groups: g['lr'] = 1e-3
    n, q = get_state_dict(m, o); dcp.load({'model': n, 'optimiser': q}, checkpoint_id=folder[0]); D['without set_state_dict, step size'] = o.param_groups[0]['lr']
    for g in o.param_groups: g['lr'] = 6e-4
    D['without set_state_dict, saved step size by hand, steps 2, 3'] = [one(m, o, s) for s in (2, 3)]
    m = split(make_model(cfg)); o = make_optimizer(m); n = get_model_state_dict(m); dcp.load({'model': n}, checkpoint_id=folder[0]); D['parameters only, steps 2, 3'] = [one(m, o, s) for s in (2, 3)]
done(D)
