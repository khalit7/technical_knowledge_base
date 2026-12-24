import torch
from page import loss_of
from trained import apart, model, x, y

package = torch._inductor.aoti_load_package("package.pt2")
columns = x.t().contiguous()                  # (64, 8): a text is a column
turned = columns.t()                          # (8, 64) again
print("same numbers:", torch.equal(turned, x))
for name, batch in (("x     ", x), ("turned", turned)):
    print(name, f"apart {apart(package(batch), model(batch)):.6f}",
          f"loss {loss_of(package, batch, y):.2f}")
