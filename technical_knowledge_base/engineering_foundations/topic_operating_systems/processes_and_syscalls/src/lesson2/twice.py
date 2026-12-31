import os
step = 1
if os.fork() == 0:
    step = 2
print("step is", step)
