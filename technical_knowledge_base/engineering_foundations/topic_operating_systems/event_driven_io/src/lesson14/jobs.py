import os, time

start = time.time()

def job(name, seconds):
    reading, writing = os.pipe()
    if os.fork() == 0:
        time.sleep(seconds)
        os.write(writing, f"{name}: step 50, loss 2.17\n".encode())
        os._exit(0)
    os.close(writing)
    return reading

def show(line):
    print(f"{time.time() - start:.1f} s  {line.decode()}", end="")
