import torch
from gpt import GPT
from write import train

torch.set_num_threads(4)
torch.manual_seed(0)
model = GPT(V=65)
train(model, 600)                          # prints the validation loss
torch.save(model.state_dict(), "gpt.pt")   # overwrites gpt.pt
