import os
if os.fork() == 0:                      # this copy becomes the program
    log = open("log.txt", "w")          # gets number 3
    os.dup2(log.fileno(), 1)            # > log.txt
    os.dup2(1, 2)                       # 2>&1
    os.execvp("python3", ["python3", "two_lines.py"])
os.wait()
