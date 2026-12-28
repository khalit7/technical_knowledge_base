"""Does the size decide whether index_add_ and the gradient of an embedding table give the same bits? 20 runs each."""
import hashlib, torch
b = lambda t: hashlib.sha256(t.cpu().numpy().tobytes()).hexdigest()
for n in (512, 131072):
    torch.manual_seed(0); w = torch.randn(43, 256, device="cuda", requires_grad=True); i = torch.randint(0, 43, (n,), device="cuda"); g = torch.randn(n, 256, device="cuda")
    A = {b(torch.autograd.grad(torch.nn.functional.embedding(i, w), w, g)[0]) for _ in range(20)}; B = {b(torch.zeros(43, 256, device="cuda").index_add_(0, i, g)) for _ in range(20)}
    print(f"{n} rows into 43 | gradient of the embedding table: {len(A)} answers in 20 | index_add_: {len(B)}")
