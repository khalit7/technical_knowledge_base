import torch
from loop import new_run, run_steps

torch.use_deterministic_algorithms(True)      # see section 6
model, optimiser, gen = new_run()
run_steps(model, optimiser, gen, 500)             # steps 0 to 499
torch.save({"model": model.state_dict(), "gen": gen.get_state()}, "run.pt")
straight = run_steps(model, optimiser, gen, 500)  # goes on without a stop

model, optimiser, gen = new_run()             # a new start
saved = torch.load("run.pt")
model.load_state_dict(saved["model"])
gen.set_state(saved["gen"])
resumed = run_steps(model, optimiser, gen, 500)

for i in (0, 1, 2, 499):
    print(f"step {500 + i}  {straight[i]:.4f}  {resumed[i]:.4f}")
