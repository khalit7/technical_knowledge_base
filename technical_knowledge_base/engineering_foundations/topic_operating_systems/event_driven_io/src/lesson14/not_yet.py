import os, time
from jobs import job

c = job("job A", 1)
os.set_blocking(c, False)
try:
    print(os.read(c, 100))
except BlockingIOError as error:
    print("not yet:", error)
time.sleep(2)
print(os.read(c, 100))
print(os.read(c, 100))
