import torch
import watched
from model import GPTConfig, get_batch, make_model

fast = torch.compile(make_model(), fullgraph=True)
fast(*get_batch(GPTConfig()))
