import json, socket, sys

conn = socket.create_connection(("203.0.113.10", 7001))
conn.sendall(sys.argv[1].encode() + b"\n")             # "short" or "long"
data = conn.recv(1024)                                 # one read
length, body = data.split(b"\n", 1)
print("announced:", int(length), " received:", len(body))
print(len(json.loads(body)["answer"]), "letters")
