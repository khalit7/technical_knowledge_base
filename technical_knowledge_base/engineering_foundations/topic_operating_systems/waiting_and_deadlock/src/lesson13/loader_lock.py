import sys, threading, time, torch
from torch.utils.data import DataLoader, Dataset

lock = threading.Lock()                      # protects a list of numbers for the log

class Rows(Dataset):
    def __len__(self): return 8
    def __getitem__(self, i):
        with lock:                     # notes that row i was read
            return torch.tensor([i])

def sender_thread():
    while True:
        with lock:
            time.sleep(0.05)           # sends the numbers over the network
        time.sleep(0.001)

if __name__ == "__main__":
    threading.Thread(target=sender_thread, daemon=True).start()
    time.sleep(0.02)
    loader = DataLoader(Rows(), batch_size=4, num_workers=2, timeout=5, multiprocessing_context=sys.argv[1])
    for batch in loader:
        print(batch.flatten().tolist())
