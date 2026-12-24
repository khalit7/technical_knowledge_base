import torch
from torch.distributed.checkpoint.format_utils import dcp_to_torch_save
from model import GPTConfig, get_batch, make_model

dcp_to_torch_save("ckpt", "whole.pt")          # writes over whole.pt
whole = torch.load("whole.pt")

cfg = GPTConfig()
model = make_model(cfg)
model.load_state_dict(whole["model"])          # an ordinary model
x, y = get_batch(cfg, whole["step"])
print(f"step {whole['step']}: loss {model(x, y)[1].item():.6f}")
