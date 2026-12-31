import os, time
start = time.time()
def say(text):
    print(f"{time.time() - start:.1f} s  {text}", flush=True)
read_end, write_end = os.pipe()
if os.fork() == 0:                              # worker 0
    for n in range(1, 8):
        os.write(write_end, bytes(16_384))
        say(f"worker 0: batch {n} is in the pipe")
    os._exit(0)
for n in range(1, 8):
    time.sleep(1)                               # one training step
    say(f"trainer:  takes batch {n}")
    os.read(read_end, 16_384)
os.wait()
