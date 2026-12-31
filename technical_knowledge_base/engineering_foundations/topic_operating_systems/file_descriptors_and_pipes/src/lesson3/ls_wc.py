import os
read_end, write_end = os.pipe()
if os.fork() == 0:                      # this copy becomes ls
    os.dup2(write_end, 1)
    os.execvp("ls", ["ls"])
if os.fork() == 0:                      # this copy becomes wc
    os.dup2(read_end, 0)
    os.execvp("wc", ["wc", "-l"])
os.close(read_end)
os.close(write_end)
os.wait()
os.wait()
