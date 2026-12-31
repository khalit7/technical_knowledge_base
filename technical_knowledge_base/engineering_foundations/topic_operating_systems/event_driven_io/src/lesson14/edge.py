import os, select

for name, extra in (("level", 0), ("edge", select.EPOLLET)):
    reading, writing = os.pipe()
    waiting = select.epoll()
    waiting.register(reading, select.EPOLLIN | extra)
    os.write(writing, b"0123456789")
    print(name)
    print("  10 bytes came:   ", len(waiting.poll(0)), "ready")
    os.read(reading, 4)
    print("  4 read, 6 left:  ", len(waiting.poll(0)), "ready")
    os.write(writing, b"x")
    print("  1 more byte came:", len(waiting.poll(0)), "ready")
