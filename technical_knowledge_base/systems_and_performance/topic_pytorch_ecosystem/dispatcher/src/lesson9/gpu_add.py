import os; os.environ['TORCH_SHOW_CPP_STACKTRACES']='1'
import torch,re
a=torch.tensor([1.,2.],device='cuda'); print(torch._C._dispatch_keys(a)); print(a+a)
def tr(f):
    try: f()
    except Exception as e:
        s=str(e); print(type(e).__name__, s.split('\n')[0]); print(re.findall(r'(?:VariableType::\(anonymous namespace\)::\w+|wrapper_[A-Za-z]+_\w+|_ops::\w+::(?:call|redispatch))',s))
tr(lambda:a+torch.ones(3,device='cuda')); tr(lambda:a+torch.ones(2)); tr(lambda:torch.ones(2)+a); tr(lambda:torch.softmax(torch.tensor([0,2,1],device='cuda'),-1))
tr(lambda:torch.softmax(torch.eye(3,device='cuda').to_sparse(),-1))
