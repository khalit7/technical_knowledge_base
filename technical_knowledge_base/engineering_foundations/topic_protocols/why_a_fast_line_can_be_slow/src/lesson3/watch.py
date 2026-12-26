"""The server's program for section 6: like send.py, but every 20 ms it also notes what Linux says about each connection, and prints one JSON line per connection at its end."""
import json, socket, struct, sys, threading, time

def answer(conn, name):
    size = int(conn.makefile("r").readline()); t0 = time.perf_counter(); notes = []; done = threading.Event()
    def look():
        while not done.wait(.02):
            i = struct.unpack("24I", conn.getsockopt(socket.IPPROTO_TCP, socket.TCP_INFO, 104)[8:])
            notes.append([round(time.time(), 3), i[18], i[23], i[15] // 1000, i[17]])            # clock, window in packets, packets sent again so far, trip in ms, ssthresh
    threading.Thread(target=look).start(); conn.sendall(b"x" * size); conn.shutdown(socket.SHUT_WR); conn.recv(1); done.set()
    print(json.dumps(dict(port=name, notes=notes)), flush=True)

server = socket.create_server(("0.0.0.0", 7001), backlog=64)
while True:
    conn, who = server.accept(); threading.Thread(target=answer, args=(conn, who[1])).start()
