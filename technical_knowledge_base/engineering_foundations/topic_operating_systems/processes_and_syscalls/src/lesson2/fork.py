import os
answer = os.fork()
if answer == 0:
    print("worker 0: fork gave me", answer, "- I am", os.getpid(), "- my parent is", os.getppid())
else:
    print("trainer:  fork gave me", answer, "- I am", os.getpid())
    os.wait()
