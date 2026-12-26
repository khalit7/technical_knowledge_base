import socket, time
question = b"GET /health HTTP/1.1\r\nHost: chat.test\r\n\r\n"

conn = socket.create_connection(("chat.test", 80), timeout=6)
conn.setsockopt(socket.SOL_SOCKET, socket.SO_KEEPALIVE, 1)       # switch the signs of life on
conn.setsockopt(socket.IPPROTO_TCP, socket.TCP_KEEPIDLE, 2)      # the first after 2 s of silence
conn.setsockopt(socket.IPPROTO_TCP, socket.TCP_KEEPINTVL, 2)     # if no answer comes: again after 2 s
conn.sendall(question)
print("first answer: ", conn.recv(999)[:15])

time.sleep(8)                                   # nobody says anything

conn.sendall(question)
print("second question is sent")
print("second answer:", conn.recv(999)[:15])
