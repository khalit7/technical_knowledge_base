import os
import numpy as np

np.ones(8192, dtype=np.uint8).tofile('two_pages.bin')
table = np.memmap('two_pages.bin', dtype=np.uint8, mode='r')
print(table[5000], flush=True)                   # page 1 of the file
os.truncate('two_pages.bin', 4096)               # somebody shortens the file to one page
print(table[5000], flush=True)
