import base64, hashlib, sys

key = sys.argv[1]                              # Sec-WebSocket-Key
fixed = "258EAFA5-E914-47DA-95CA-C5AB0DC85B11" # from the RFC, always the same
digest = hashlib.sha1((key + fixed).encode()).digest()
print(base64.b64encode(digest).decode())
