import os
print("before: I am process", os.getpid(), flush=True)
os.execvp("sh", ["sh", "-c", "echo after: I am process $$"])
print("nobody will ever read this line")
