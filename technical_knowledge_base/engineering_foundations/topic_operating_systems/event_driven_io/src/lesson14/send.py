import socket, sys, time

c = socket.create_connection(("127.0.0.1", 5000))
for step in (50, 100):
    c.sendall(f"{sys.argv[1]}: step {step}\n".encode())
    time.sleep(1)
