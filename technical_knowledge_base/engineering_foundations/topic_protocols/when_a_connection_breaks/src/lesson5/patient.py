import httpx, socket

signs_of_life = [
    (socket.SOL_SOCKET, socket.SO_KEEPALIVE, 1),        # switch them on
    (socket.IPPROTO_TCP, socket.TCP_KEEPIDLE, 2),       # the first after 2 s of silence
    (socket.IPPROTO_TCP, socket.TCP_KEEPINTVL, 2),      # unanswered: again after 2 s
]
client = httpx.Client(
    transport=httpx.HTTPTransport(socket_options=signs_of_life),
    timeout=httpx.Timeout(60, connect=5),               # open within 5 s; then at most 60 s of silence
)
answer = client.post("http://chat.test/v1/messages", json={"question": "What colour is the sky?"})
print(answer.status_code, answer.json()["answer"])
