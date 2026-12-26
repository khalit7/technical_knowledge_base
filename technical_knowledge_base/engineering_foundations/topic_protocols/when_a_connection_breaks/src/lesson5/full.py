"""A program with a small waiting room that is busy for a while.  python full.py PORT SEATS SECONDS"""
import socket, sys, time
port, seats, busy = int(sys.argv[1]), int(sys.argv[2]), float(sys.argv[3])

door = socket.create_server(("0.0.0.0", port), backlog=seats)
time.sleep(busy)                                # busy: nobody is let in
while True:
    conn, who = door.accept()                   # let the next one in
    conn.recv(999); conn.sendall(b"hello\n"); conn.close()
