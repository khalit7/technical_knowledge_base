"""Evidence on 2.16.0 (CPU) for the corrections listed at the top of the Advanced tab. usage: python -B old_claims.py > old_claims.txt"""
import torch,warnings
b=torch.ones(3);d=b.data;d.add_(1);print('data',b._version,d._version,b.detach()._version); v=b[0:1];v.add_(1);print(b._version,v._version,b.detach()._version)
x=torch.tensor([.5,-1.,2.],requires_grad=True);y=x.sigmoid();y.data.mul_(2);y.sum().backward();print('via data',x.grad)
x=torch.tensor([.5,-1.,2.],requires_grad=True);x.sigmoid().sum().backward();print('sum sigmoid',x.grad,2*x.grad)
t=torch.randn(4,8,dtype=torch.bfloat16)
import torch.nn.functional as F
with torch.autocast('cpu',dtype=torch.bfloat16):
    print('softmax',torch.softmax(t,-1).dtype,'ln',F.layer_norm(t,(8,)).dtype,'sum',t.sum().dtype,'ce',F.cross_entropy(t,torch.tensor([0,1,2,3])).dtype, 'mse', F.mse_loss(t,t).dtype)
from torch.utils.checkpoint import checkpoint
with warnings.catch_warnings(record=True) as w:
    warnings.simplefilter('always'); checkpoint(lambda q:q*2,torch.ones(2,requires_grad=True)); print([str(q.message)[:330] for q in w])
print('half', torch.tensor([2.**-24, 2.**-25, 2.**-26]).half(), torch.tensor(65520.).half())
