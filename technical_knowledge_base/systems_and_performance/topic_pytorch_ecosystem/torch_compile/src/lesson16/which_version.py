# which version of the small GPT serves which length T (Advanced, Fig. 1): T = 64, 32, 48, 16, 1, 64 gives versions 1, 2, 2, 2, 3, 2 on PyTorch 2.16.0
import torch, torch._dynamo as d
from model import GPTConfig,get_batch,make_model
torch.set_num_threads(4)
n=0
def tag(g,i):
    global n; n+=1;k=n
    def r(*a): print('   runs version',k); return g(*a)
    return r
m=make_model(); f=torch.compile(m,backend=tag); x,y=get_batch(GPTConfig(),0)
m.eval()
with torch.no_grad():
    for T in (64,32,48,16,1,64): print('T',T,'versions so far',n); f(x[:,:T])
