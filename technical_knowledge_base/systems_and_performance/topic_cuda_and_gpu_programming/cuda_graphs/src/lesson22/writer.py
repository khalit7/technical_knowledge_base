"""The small GPT of the PyTorch course, trained for 1,000 steps on its text, and the step that writes one character. Used by the other programs of this folder."""
import os, sys, statistics, time
sys.path.insert(0, os.path.join(os.path.dirname(os.path.realpath(__file__)), '../../../../topic_pytorch_ecosystem/src/model'))
import torch
from model import DATA, GPTConfig, decode, get_batch, make_model, make_optimizer, train_step

config = GPTConfig()


def trained():
    model = make_model(config, 'cuda'); opt = make_optimizer(model)
    for i in range(1000): train_step(model, opt, *get_batch(config, i, 'cuda'))
    return model.eval()


def start_window(windows=1): return torch.stack([DATA[8 * i % 1000: 8 * i % 1000 + 64] for i in range(windows)]).to('cuda')


def writer(model, window):
    """one character for each window: scores, the best character, and it moves into the window"""
    @torch.no_grad()
    def write():
        scores = model(window)[0][:, -1]
        new = scores.argmax(-1, keepdim=True)
        window.copy_(torch.cat([window[:, 1:], new], 1))
        return new
    return write


def record(fn, pool=None):
    graph = torch.cuda.CUDAGraph()
    with torch.cuda.graph(graph, pool=pool): out = fn()
    return graph, out


def wall(fn, n=101, warm=50):
    for _ in range(warm): fn()
    torch.cuda.synchronize(); t = []
    for _ in range(n): a = time.perf_counter(); fn(); torch.cuda.synchronize(); t.append((time.perf_counter() - a) * 1e6)
    return statistics.median(t)
