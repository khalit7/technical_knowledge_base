import torch
from page import chars, ids
from small import small_gpt, use, with_our_attention, with_pytorch

model = small_gpt(with_pytorch)
model.load_state_dict(torch.load("ours.pt"))


@torch.no_grad()
def write(text, more):
    for _ in range(more):
        # the last 64 characters; a short text is filled up behind its end
        window = text[-64:]
        x = torch.tensor([[chars.index(c) for c in window.ljust(64)]]).cuda()
        text += chars[model(x)[0, len(window) - 1].argmax()]
    return text


for name, mix in [("PyTorch", with_pytorch), ("ours   ", with_our_attention)]:
    use(model, mix)
    print(name, repr(write("Alice was ", 50)))
