"""argv: case. early: persistent workers started before the lock-holding thread; plain: same without persistent_workers; preload_thread: forkserver whose preloaded module starts a lock-holding thread"""
import sys,threading,time,torch,multiprocessing as mp
from torch.utils.data import DataLoader,Dataset
case=sys.argv[1] if len(sys.argv)>1 else ''
if case.startswith('fs_'): import noisy; lock=noisy.lock
else: lock=threading.Lock()
class Rows(Dataset):
    def __len__(s): return 8
    def __getitem__(s,i):
        with lock: return torch.tensor([i])
def sender():
    while True:
        with lock: time.sleep(.05)
        time.sleep(.001)
if __name__=="__main__":
    ctx='forkserver' if case.startswith('fs_') else 'fork'
    if case=='fs_preload': mp.set_forkserver_preload(['noisy'])
    if case=='fs_torch': mp.set_forkserver_preload(['torch'])
    pw=case in('early','late')
    L=DataLoader(Rows(),batch_size=4,num_workers=2,timeout=5,multiprocessing_context=ctx,persistent_workers=pw)
    def go(n):
        try: print(case,n,[b.flatten().tolist() for b in L],flush=True)
        except RuntimeError as e: print(case,n,str(e)[:60],flush=True)
    if case in('early','plain'): go('first pass, before the thread')
    if not case.startswith('fs_'): threading.Thread(target=sender,daemon=True).start(); time.sleep(.02)
    go('pass with the thread'); go('one more')
    import os; os._exit(0)
