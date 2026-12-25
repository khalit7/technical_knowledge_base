import torch
from peft import LoraConfig, get_peft_model
from gpt import GPT
from page import batch, chars, loss_of

torch.manual_seed(0)
model = GPT(len(chars))
where = LoraConfig(r=8, target_modules=["qkv", "proj", "fc"])
model = get_peft_model(model, where)      # the only new lines
learn = [p for p in model.parameters() if p.requires_grad]
print("learned:", sum(p.numel() for p in learn), "of",
      sum(p.numel() for p in model.parameters()))
optimiser = torch.optim.AdamW(learn, lr=6e-4)

x, y = batch(0)
loss_of(model, x, y).backward()           # the loop stays as it is
names = [n for n, p in model.named_parameters()
         if p.grad is not None]
print(len(names), "tensors have a slope, the first two:")
print(names[0])
print(names[1])
