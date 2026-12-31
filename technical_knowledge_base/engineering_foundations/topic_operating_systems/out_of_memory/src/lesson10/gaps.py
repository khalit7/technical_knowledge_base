import sys,ctypes,torch
from torch import nn
class MI(ctypes.Structure): _fields_=[(k,ctypes.c_size_t) for k in 'arena ordblks smblks hblks hblkhd usmblks fsmblks uordblks fordblks keepcost'.split()]
c=ctypes.CDLL(None); c.mallinfo2.restype=MI
def rss(): return next(int(l.split()[1])*1024/1e6 for l in open('/proc/self/status') if l.startswith('VmRSS'))
kind=sys.argv[1]
model=nn.Sequential(nn.Linear(256,1024),nn.ReLU(),nn.Linear(1024,1024),nn.ReLU(),nn.Linear(1024,1))
total,last=0,[]
for step in range(1,301):
    rows=torch.randn(256,256); loss=(model(rows)**2).mean(); total+=loss.item()
    if kind=='buffer': last=(last+[torch.randn(256,1024)])[-100:]
    if step in (1,50,100,150,200,300):
        m=c.mallinfo2(); print(f'{kind} step {step} rss {rss():.1f} heap {m.arena/1e6:.1f} used {m.uordblks/1e6:.1f} holes {m.fordblks/1e6:.1f} own mappings {m.hblks} {m.hblkhd/1e6:.1f}; list {sum(t.nbytes for t in last)/1e6:.1f}',flush=True)
