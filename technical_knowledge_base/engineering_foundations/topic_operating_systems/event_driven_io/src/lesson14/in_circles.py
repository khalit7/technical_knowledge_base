import os, time
from jobs import job, show

connections = [job("job A", 3), job("job B", 1), job("job C", 2)]
for c in connections:
    os.set_blocking(c, False)
questions = 0
while connections:
    for c in list(connections):
        questions += 1
        try:
            line = os.read(c, 100)
        except BlockingIOError:
            continue
        if line:
            show(line)
        else:
            connections.remove(c)
print(f"{questions:,} questions, {time.process_time():.2f} s of CPU time")
