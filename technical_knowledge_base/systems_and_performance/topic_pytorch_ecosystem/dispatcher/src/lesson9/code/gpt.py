from collections import Counter
from model import GPTConfig, get_batch, make_model     # lesson 7's model
from watch import Watch

config = GPTConfig()
model = make_model(config)
x, y = get_batch(config, step=0)

with Watch() as there:
    scores, loss = model(x, y)
with Watch() as back:
    loss.backward()

print(len(there.names), "forward,", len(back.names), "backward")
for seen in (there, back):
    for name, count in Counter(seen.names).most_common():
        print(f"{count:4} {name}")
    print()
