import os, threading
from jobs import job, show

def serve(c):
    show(os.read(c, 100))

connections = [job("job A", 3), job("job B", 1), job("job C", 2)]
for c in connections:
    threading.Thread(target=serve, args=(c,)).start()
