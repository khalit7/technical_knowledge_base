"""Lesson 17, section 7: how far one training step moves a weight, as a share of the step of its 4-bit scale (largest of 32 neighbours / 7). The small GPT, on the processor, all weight matrices whose rows are a multiple of 32 long."""
import os, sys; H = os.path.dirname(os.path.realpath(__file__)); sys.path.insert(0, H + '/../../../../topic_pytorch_ecosystem/src/model')
import torch; from model import GPTConfig, make_model, get_batch, make_optimizer, train_step
torch.set_num_threads(4); cfg = GPTConfig(); m = make_model(cfg, 'cpu'); o = make_optimizer(m); ps = [p for _, p in m.named_parameters() if p.dim() == 2 and p.shape[1] % 32 == 0]
for k in range(1, 301):
    look = k in (1, 50, 150, 299, 300)
    if look: old = [p.detach().clone() for p in ps]
    train_step(m, o, *get_batch(cfg, k - 1, 'cpu'))
    if look:
        d = torch.cat([((p.detach() - q).abs().reshape(-1, 32) / (q.reshape(-1, 32).abs().amax(1, keepdim=True).clamp_min(1e-12) / 7)).flatten() for p, q in zip(ps, old)])
        print(f'training step {k} | {d.numel()} weights | median {d.median():.4f} of a scale step | above one half {100 * (d > .5).double().mean():.4f} %', flush=True)
