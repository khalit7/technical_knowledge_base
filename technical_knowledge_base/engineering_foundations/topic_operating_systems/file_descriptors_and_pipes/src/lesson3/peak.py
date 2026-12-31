# the DataLoader of pictures.py, while a thread adds up how much of /dev/shm is in use; prints the peak in batches
import os, threading, time, torch, sys
sys.path.insert(0, "/work")
from torch.utils.data import DataLoader
from pictures import Pictures
if __name__ == "__main__":
    base = 64*3*224*224*4; peak = [0]; stop = [0]
    def watch():
        while not stop[0]:
            s = os.statvfs("/dev/shm"); peak[0] = max(peak[0], (s.f_blocks - s.f_bfree) * s.f_frsize); time.sleep(.0005)
    threading.Thread(target=watch, daemon=True).start()
    for b in DataLoader(Pictures(), batch_size=64, num_workers=2, multiprocessing_context="forkserver"): time.sleep(.5)
    stop[0] = 1; print(f"peak {peak[0]/base:.2f} batches")
