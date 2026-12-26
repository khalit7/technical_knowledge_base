from hpack import Encoder

headers = [
    (":method", "POST"),
    (":scheme", "https"),
    (":authority", "chat.test"),
    (":path", "/v1/messages"),
    ("content-type", "application/json"),
    ("x-api-key", "demo-key-ana-not-real"),
]

encoder = Encoder()        # one for the whole connection
for n in (1, 2, 3):
    line = encoder.encode(headers)
    print(f"request {n}: {len(line)} bytes")
    if len(line) < 20:
        print("  ", line.hex(" "))
