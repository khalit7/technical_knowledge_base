import json, signal, time
stop = False

def please_stop(number, frame):
    global stop
    stop = True

signal.signal(signal.SIGTERM, please_stop)
step = 0
while not stop:
    time.sleep(0.5)                  # stands for the work of one step
    step += 1
    print("step", step, flush=True)
with open("ckpt.json", "w") as f:
    json.dump({"step": step}, f)
print("stopped after step", step, "- checkpoint saved", flush=True)
