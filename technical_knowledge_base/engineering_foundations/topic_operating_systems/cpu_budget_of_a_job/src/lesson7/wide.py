import sys, time
import torch

if len(sys.argv) > 1:
    torch.set_num_threads(int(sys.argv[1]))
model = torch.nn.Sequential(
    torch.nn.Linear(1000, 1000), torch.nn.ReLU(),
    torch.nn.Linear(1000, 1000), torch.nn.ReLU(),
    torch.nn.Linear(1000, 10))
optimizer = torch.optim.SGD(model.parameters(), lr=0.01)
features = torch.randn(256, 1000)
labels = torch.randint(10, (256,))

for step in range(110):
    if step == 10:                       # the first ten steps are a warm-up
        start, cpu = time.perf_counter(), time.process_time()
    loss = torch.nn.functional.cross_entropy(model(features), labels)
    optimizer.zero_grad()
    loss.backward()
    optimizer.step()

print(f"{torch.get_num_threads()} threads: 100 steps in "
      f"{time.perf_counter() - start:.1f} s, "
      f"{time.process_time() - cpu:.1f} s of CPU time")
