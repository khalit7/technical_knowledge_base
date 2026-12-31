import select, socket

door = socket.create_server(("127.0.0.1", 5000))
waiting = select.epoll()
waiting.register(door, select.EPOLLIN)
connections = {}

while True:
    for number, what in waiting.poll():
        if number == door.fileno():
            c, address = door.accept()
            connections[c.fileno()] = c
            waiting.register(c, select.EPOLLIN)
            continue
        try:
            line = connections[number].recv(100)
        except OSError:
            line = b""
        if line:
            print(f"on {number}: {line.decode()}", end="")
        else:
            connections.pop(number).close()
