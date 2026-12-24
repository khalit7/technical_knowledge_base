"""CPU only. How surprising are the tokens of the hand-checked rollout to the untrained model, by who wrote them? And how often are 8 tries told apart by the reward?"""
import json,torch,common as C
from transformers import AutoTokenizer,AutoModelForCausalLM
torch.set_num_threads(4)
h=json.load(open("out/p1_rollout_by_hand.json")); tok=AutoTokenizer.from_pretrained(C.PATH_)
ids=tok(h["prompt"],add_special_tokens=False)["input_ids"]; n=len(ids); assert n==h["prompt_tokens"],(n,h["prompt_tokens"])
who=[None]*n
for s in h["segments"]:
    x=tok(s["text"],add_special_tokens=False)["input_ids"]; assert len(x)==s["tokens"],(len(x),s["tokens"]); ids+=x; who+=[s["writer"]]*len(x)
m=AutoModelForCausalLM.from_pretrained(C.PATH_,dtype=torch.float32).eval()
with torch.no_grad(): lp=torch.log_softmax(m(torch.tensor([ids])).logits[0].float(),-1)
out={}
for w in("model","harness"):
    v=[-float(lp[i-1,ids[i]]) for i in range(n,len(ids)) if who[i]==w]; out[w]=dict(tokens=len(v),sum=round(sum(v),2),mean=round(sum(v)/len(v),4))
out["prompt_tokens"]=n; out["advantage"]=h["advantage"]; json.dump(out,open("out/mask_cpu.json","w"),indent=1); print(out)
