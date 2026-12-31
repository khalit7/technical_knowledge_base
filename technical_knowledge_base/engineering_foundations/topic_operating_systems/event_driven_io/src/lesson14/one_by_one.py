import os
from jobs import job, show

connections = [job("job A", 3), job("job B", 1), job("job C", 2)]
for c in connections:
    show(os.read(c, 100))
