from loop import new_run, run_steps

model, optimiser, gen = new_run()
run_steps(model, optimiser, gen, 500)
for name, p in model.named_parameters():
    print(name, tuple(p.shape), p.nbytes, "bytes")
print("the optimiser's memory for it:")
for name, value in optimiser.state_dict()["state"][0].items():
    print(name, tuple(value.shape), value.nbytes, "bytes")
