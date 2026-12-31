import threading, time

queue = []
looks = 0

def loader():
    time.sleep(1)                # makes a batch
    queue.append("batch 0")

threading.Thread(target=loader).start()
while not queue:
    looks += 1
    time.sleep(0.01)
print(f"looks: {looks:,}   CPU time: {time.process_time():.2f} s")
