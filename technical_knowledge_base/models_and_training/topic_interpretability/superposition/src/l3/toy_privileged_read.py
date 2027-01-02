"""toy_privileged_read.py (lesson 3): which features each neuron of the ReLU hidden layer toy responds to, from the saved weights
(~/kb_data/interp/l3/toy_privileged.pt, written by toy_privileged.py). Feature i alone at value 1 gives neuron k the value ReLU(W[k, i]);
the neuron responds to feature i when feature i is kept (arrow longer than 0.5) and that value is at least half the neuron's largest
such value (and above 0.1). A negative weight only silences the neuron, so it does not count. Adds resp_hist, resp_best_hist to
out/toy_privileged.json."""
import json, os, torch
H = os.path.dirname(os.path.abspath(__file__)); J = os.path.join(H, "out", "toy_privileged.json")
T = json.load(open(J)); D = torch.load(os.path.expanduser("~/kb_data/interp/l3/toy_privileged.pt"))
W = D["W"]; L = D["loss"]                                   # [K, S, m, n]
kept = W.norm(dim=2) > 0.5                                  # [K, S, n]
R = W.clamp_min(0) * kept[:, :, None, :]
mx = R.max(-1, keepdim=True).values
resp = ((R >= 0.5 * mx) & (R > 0.1)).sum(-1)                 # [K, S, m]
K = W.shape[0]
T["resp_hist"] = [[int((resp[k] == j).sum()) for j in range(7)] for k in range(K)]
T["resp_best_hist"] = [[int((resp[k, int(L[k].argmin())] == j).sum()) for j in range(7)] for k in range(K)]
json.dump(T, open(J, "w"), separators=(",", ":"))
print(T["resp_hist"], T["resp_best_hist"])
