"""One real rollout by hand: who wrote each token, which are in the loss, the reward, the advantage."""
import torch,json,sys,common as C
from transformers import AutoTokenizer
run=sys.argv[1]; B=torch.load(f"out/{run}/batch0.pt",weights_only=False); o=B["out"]; tok=AutoTokenizer.from_pretrained(C.PATH_)
ro=[json.loads(l) for l in open(f"out/{run}/rollouts.jsonl")][:144]
print({k:tuple(v.shape) for k,v in o.items() if v is not None})
# rows of the batch are in generation order: match by question
N=o["completion_ids"].shape[0]; bad=[]; frac=[]
for i in range(N):
    ids=o["completion_ids"][i][o["completion_mask"][i].bool()].tolist(); m=o["tool_mask"][i][o["completion_mask"][i].bool()].tolist()
    # independent rule: a harness token is anything from the <|im_end|> after </tool_call> up to and including '<|im_start|>assistant\n'
    exp=[1]*len(ids); j=0; as_=tok("<|im_start|>assistant\n")["input_ids"]
    while j<len(ids):
        if ids[j]==C.CALL_END and j+1<len(ids):
            k=j+1
            while ids[k:k+3]!=as_: k+=1
            for x in range(j+1,k+3): exp[x]=0
            j=k+3
        else: j+=1
    if exp!=m: bad.append(i)
    frac.append((sum(m),len(m)))
print("rollouts whose mask differs from the independent rule:",len(bad),"of",N,bad[:5]); print("model-written tokens",sum(a for a,_ in frac),"of",sum(b for _,b in frac),"completion tokens")
R=torch.tensor([r["reward"] for r in ro]).view(-1,8); A=((R-R.mean(1,keepdim=True))/(R.std(1,keepdim=True)+1e-4)).view(-1); lib=o["advantages"].cpu().float()
print("advantage by hand vs library, max gap",float((A-lib).abs().max()))
cand=[i for i in range(144) if ro[i]["searches"]==2 and ro[i]["em"]==1] or [i for i in range(144) if ro[i]["em"]==1 and ro[i]["searches"]>=1]
i=cand[0]; g=i//8; print("group rewards",[round(x,3) for x in R[g].tolist()],"mean",R[g].mean().item(),"std",R[g].std().item(),"advantages",[round(x,2) for x in lib[g*8:g*8+8].tolist()])
ids=o["completion_ids"][i][o["completion_mask"][i].bool()].tolist(); m=o["tool_mask"][i][o["completion_mask"][i].bool()].tolist(); seg=[]
for t,k in zip(ids,m):
    if not seg or seg[-1][0]!=k: seg.append([k,[]])
    seg[-1][1].append(t)
S=[dict(writer="model" if k else "harness",in_loss=bool(k),tokens=len(t),text=tok.decode(t)) for k,t in seg]
p=o["prompt_ids"][i][o["prompt_mask"][i].bool()].tolist()
json.dump(dict(step=0,qid=ro[i]["qid"],question=B["inputs"][i]["question"],gold=ro[i]["gold"],prompt=tok.decode(p),prompt_tokens=len(p),segments=S,reward=ro[i]["reward"],f1=ro[i]["f1"],em=ro[i]["em"],answer=ro[i]["answer"],group_rewards=R[g].tolist(),group_answers=[ro[x]["answer"] for x in range(g*8,g*8+8)],group_searches=[ro[x]["searches"] for x in range(g*8,g*8+8)],advantage=float(lib[i]),group_advantages=lib[g*8:g*8+8].tolist()),open(f"out/{run}_rollout_by_hand.json","w"),indent=1)
print("GOLD",ro[i]["gold"],"reward",ro[i]["reward"],"adv",float(lib[i])); print(tok.decode(p)[-700:]); [print(f"[{s['writer']}, {s['tokens']} tokens, loss={s['in_loss']}]",s["text"][:300]) for s in S]
print("group answers",[ro[x]["answer"] for x in range(g*8,g*8+8)])
