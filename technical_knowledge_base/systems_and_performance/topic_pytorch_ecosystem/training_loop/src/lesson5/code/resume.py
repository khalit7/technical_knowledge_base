import torch
from loop import new_run, run_steps

torch.use_deterministic_algorithms(True)
model, optimiser, gen = new_run()
run_steps(model, optimiser, gen, 500)
torch.save({"model": model.state_dict(), "optimiser": optimiser.state_dict(),
            "gen": gen.get_state(), "step": 500}, "run.pt")
straight = run_steps(model, optimiser, gen, 500)

model, optimiser, gen = new_run()             # a new start
saved = torch.load("run.pt")
model.load_state_dict(saved["model"])
optimiser.load_state_dict(saved["optimiser"])
gen.set_state(saved["gen"])
resumed = run_steps(model, optimiser, gen, 1000 - saved["step"])
print("all 500 losses equal:", resumed == straight)
