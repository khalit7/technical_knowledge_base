"""Lesson 17, section 8: the wide layer of the first layer of the small GPT, trained for 300 steps on the processor, in 4 bits with several group sizes. Miss: root of the mean square of (4-bit weight - weight), divided by the same of the weights; and for the results on real inputs."""
import os, sys; H = os.path.dirname(os.path.realpath(__file__)); sys.path.insert(0, H + '/../../../../topic_pytorch_ecosystem/src/model')
import torch; from model import GPTConfig, make_model, get_batch, make_optimizer, train_step
torch.set_num_threads(4); cfg = GPTConfig(); m = make_model(cfg, 'cpu'); o = make_optimizer(m)
for k in range(300): loss = train_step(m, o, *get_batch(cfg, k, 'cpu'))
print(f'loss after 300 steps {loss.item():.3f}'); fc = m.blocks[0].mlp.fc; W = fc.weight.detach().double(); X = []
h = fc.register_forward_hook(lambda _, i, __: X.append(i[0].detach())); m(get_batch(cfg, 300, 'cpu')[0]); h.remove(); x = X[0].reshape(-1, 256).double(); rms = lambda t: t.square().mean().sqrt().item()
print('weights', tuple(W.shape), f'usual size {rms(W):.4f}, largest {W.abs().max():.4f}')
for g in (8, 16, 32, 64, 128, 256):
    w = W.reshape(-1, g); s = w.abs().amax(1, keepdim=True) / 7; q = ((w / s).round() * s).reshape(W.shape); print(f'group {g} | miss of the weights {100 * rms(q - W) / rms(W):.2f} % | miss of the results {100 * rms(x @ (q - W).T) / rms(x @ W.T):.2f} % | mean step {s.mean():.4f}')
