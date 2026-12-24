import torch

score = torch.tensor(6.).log()      # 1.7918, for 'h' after 'e'
score.requires_grad = True
part = score.exp()                  # 6
total = part + 4                    # 'e' and 's' add 1 + 3
prob = part / total                 # 0.6
loss = -prob.log()                  # 'h' came: 0.5108

def show(node, depth=0):
    print("    " * depth + node.name())
    for earlier, _ in node.next_functions:
        if earlier is not None:     # None: this input has no mark
            show(earlier, depth + 1)

show(loss.grad_fn)
total_node = prob.grad_fn.next_functions[1][0]
print(prob.grad_fn.next_functions[0][0]
      is total_node.next_functions[0][0])   # one exp node, or two?
