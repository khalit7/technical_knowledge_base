from torch.profiler import profile, record_function, schedule
from job import backward, endless, forward, load, report, update

def labelled_step(batches):
    with record_function("load"):
        x, y = load(batches)
    with record_function("forward"):
        scores, loss = forward(x, y)
    with record_function("backward"):
        backward(loss)
    with record_function("update"):
        update()
    with record_function("report"):
        report(scores, loss, y)

def record(steps=3):
    batches = endless()
    with profile(schedule=schedule(wait=5, warmup=2, active=steps, repeat=1)) as prof:
        for _ in range(5 + 2 + steps):
            labelled_step(batches)
            prof.step()         # tells the schedule that a step is over
    return prof

if __name__ == "__main__":
    prof = record()
    print(prof.key_averages().table(sort_by="self_cpu_time_total", row_limit=12))
    prof.export_chrome_trace("step.json")   # overwrites an older step.json
