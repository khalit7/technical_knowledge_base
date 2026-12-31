# WRONG: the handler saves, wherever the program is
import json, signal, sys, time
model = {"layer1": 0, "layer2": 0}   # how many updates each layer has had

def save_now(number, frame):
    print("saved:", json.dumps(model), flush=True)
    sys.exit(0)

signal.signal(signal.SIGTERM, save_now)
while True:
    model["layer1"] += 1
    time.sleep(0.2)                  # the update goes on
    model["layer2"] += 1
    time.sleep(0.2)                  # the next batch
