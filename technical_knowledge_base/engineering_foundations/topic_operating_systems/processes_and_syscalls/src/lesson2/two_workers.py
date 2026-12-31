import os
for number in range(2):
    if os.fork() == 0:
        print("worker", number, "works", flush=True)
        os._exit(0)
for number in range(2):
    os.wait()
print("trainer: both have ended")
