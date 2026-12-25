import torch
from transformers import AutoModelForCausalLM, LlamaConfig
from transformers import LlamaForCausalLM

small = LlamaConfig(vocab_size=43, hidden_size=64, intermediate_size=128,
                    num_hidden_layers=2, num_attention_heads=4)
model = LlamaForCausalLM(small).to(torch.bfloat16)
model.save_pretrained("tiny")                    # a file in 16 bits

load = AutoModelForCausalLM.from_pretrained
print("nothing said ", load("tiny").dtype)
print("asked for it ", load("tiny", dtype=torch.float32).dtype)
