import threading
step = 1
def work():
    global step
    step = 2
t = threading.Thread(target=work)
t.start()
t.join()
print("step is", step)
