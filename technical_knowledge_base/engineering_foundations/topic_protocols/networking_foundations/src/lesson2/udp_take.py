import socket

box = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
box.bind(("", 7002))
box.settimeout(2)                                            # stop after two quiet seconds
try:
    while True:
        message, sender = box.recvfrom(1024)
        print(message.decode())
except TimeoutError:
    print("nothing more")
