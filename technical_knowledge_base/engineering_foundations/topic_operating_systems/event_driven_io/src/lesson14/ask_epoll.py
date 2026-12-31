import os, select, time
from jobs import job, show

connections = [job("job A", 3), job("job B", 1), job("job C", 2)]
waiting = select.epoll()
for c in connections:
    waiting.register(c, select.EPOLLIN)
questions = 0
while connections:
    questions += 1
    for c, what in waiting.poll():
        line = os.read(c, 100)
        if line:
            show(line)
        else:
            waiting.unregister(c)
            connections.remove(c)
print(f"{questions} questions, {time.process_time():.2f} s of CPU time")
