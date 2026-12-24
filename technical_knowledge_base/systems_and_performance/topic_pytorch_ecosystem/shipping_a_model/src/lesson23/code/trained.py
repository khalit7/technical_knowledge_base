import torch
from book import val_ids
from gpt import GPT
from page import loss_of

torch.set_num_threads(4)
torch.set_grad_enabled(False)              # we only run the model
model = GPT(V=65)
model.load_state_dict(torch.load("gpt.pt"))
model.eval()

x = val_ids[:512].view(8, 64).clone()      # 8 texts, 64 characters each
y = val_ids[1:513].view(8, 64).clone()     # the characters that follow


def apart(a, b):                           # largest difference of two scores
    return (a - b).abs().max().item()
