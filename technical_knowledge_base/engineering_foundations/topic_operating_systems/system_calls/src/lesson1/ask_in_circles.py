import os
os.set_blocking(0, False)          # do not let me sleep: say at once if nothing is there
tries = 0
while True:
    tries += 1
    try:
        name = os.read(0, 100)
        break
    except BlockingIOError:        # nothing there yet
        pass
print("got", name.decode().strip(), "after asking", tries, "times")
