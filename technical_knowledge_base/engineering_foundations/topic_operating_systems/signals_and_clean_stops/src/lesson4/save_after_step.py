import json, signal, time
model = {"layer1": 0, "layer2": 0}   # how many updates each layer has had
stop = False

def please_stop(number, frame):
    global stop
    stop = True

signal.signal(signal.SIGTERM, please_stop)
while not stop:
    model["layer1"] += 1
    time.sleep(0.2)                  # the update goes on
    model["layer2"] += 1
    time.sleep(0.2)                  # the next batch
print("saved:", json.dumps(model), flush=True)
