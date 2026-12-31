import resource
import numpy as np

def faults():
    return resource.getrusage(resource.RUSAGE_SELF).ru_minflt

table = np.memmap('data.bin', dtype=np.float32, mode='r')
table = table.reshape(10000, 256)

for row in (5000, 5001, 9000):
    before = faults()
    number = float(table[row, 0])
    new, page = faults() - before, row * 1024 // 4096
    print(f'row {row:,}: page {page:,}, {new} fault(s)')
