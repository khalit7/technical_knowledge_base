"""short.py: an epoch whose last batch is shorter: the seconds of each step of the compiled small GPT with 8, 8, 8, 5, 8, 8, 8, 5 windows. One JSON line."""
import json, time, torch
from model import GPTConfig, get_batch, make_model
torch.set_num_threads(4); d = 'cuda' if torch.cuda.is_available() else 'cpu'; wait = torch.cuda.synchronize if d == 'cuda' else (lambda: None)
m = make_model(GPTConfig(), d); f = torch.compile(m); opt = torch.optim.AdamW(m.parameters(), lr=6e-4); T = []
for i, b in enumerate((8, 8, 8, 5) * 2):
    x, y = get_batch(GPTConfig(), i, d); wait(); a = time.perf_counter(); _, l = f(x[:b], y[:b]); l.backward(); opt.step(); opt.zero_grad(); wait(); T.append([b, round(time.perf_counter() - a, 4)])
print('JSON ' + json.dumps(T))
