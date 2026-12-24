import torch

score = torch.tensor(6.).log()        # 1.7918, for 'h' after 'e'
score.requires_grad = True
part = score.exp()                    # 6
prob = part / (part + 4)              # 'e' and 's' add 1 + 3
loss = -prob.log()                    # 'h' came

for t in (score, part, prob, loss):
    print(t)
print(part.requires_grad, part.is_leaf)
loss.backward()
print(score.grad)
