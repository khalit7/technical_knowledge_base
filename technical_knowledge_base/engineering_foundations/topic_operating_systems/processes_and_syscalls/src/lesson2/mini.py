import os
while True:
    words = input("mini$ ").split()
    if os.fork() == 0:
        os.execvp(words[0], words)
    os.wait()
