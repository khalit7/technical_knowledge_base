import torch
from model import make_model

model = make_model()
fast = torch.compile(model)
print("model:  ", list(model.state_dict())[0])
print("fast:   ", list(fast.state_dict())[0])
print("same numbers:", fast.state_dict()["_orig_mod.tok.weight"].data_ptr() == model.state_dict()["tok.weight"].data_ptr())

try:
    make_model().load_state_dict(fast.state_dict())
except RuntimeError as error:
    print(str(error)[:120], "...")

model.compile()                # the other way: the model itself
print("model after model.compile():", list(model.state_dict())[0])
