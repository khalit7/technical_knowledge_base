import socket, time
question = b"GET /health HTTP/1.1\r\nHost: chat.test\r\n\r\n"

conn = socket.create_connection(("chat.test", 80), timeout=6)
conn.sendall(question)
print("first answer: ", conn.recv(999)[:15])

time.sleep(8)                                   # nobody says anything

conn.sendall(question)
print("second question is sent")
print("second answer:", conn.recv(999)[:15])
