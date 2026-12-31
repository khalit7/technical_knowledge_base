import ctypes, threading, time

def wrong_address():
    ctypes.string_at(0)

threading.Thread(target=wrong_address).start()
time.sleep(1)
print("the other thread goes on")
