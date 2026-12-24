"""Greedy answers. usage: evalrun.py <split> <out name> <modes: none,rag3,rag6,tool> [adapter dir]"""
import sys,os,json,time,traceback,common as C
sys.excepthook=lambda *a:(traceback.print_exception(*a),sys.stderr.flush(),sys.stdout.flush(),os._exit(1))   # never hang on an engine child
from vllm import LLM,SamplingParams
from vllm.lora.request import LoRARequest
from transformers import AutoTokenizer
from trl.chat_template_utils import add_response_schema,parse_response
from transformers.utils import get_json_schema
MAXC=C.MAXC
def tool_ids(tok,contents):
    m=[dict(role="user",content="dummy"),dict(role="assistant",content="",tool_calls=[dict(type="function",function=dict(name="search",arguments={}))])]
    a=tok.apply_chat_template(m,tokenize=True,return_dict=False)
    while not tok.decode(a[-1:]).strip(): a=a[:-1]
    b=tok.apply_chat_template(m+[dict(role="tool",name="search",content=c) for c in contents],tokenize=True,add_generation_prompt=True,return_dict=False)
    assert b[:len(a)]==a; return [C.IM_END]+b[len(a):]
def run(llm,tok,rows,mode,lora=None):
    sp=lambda n:SamplingParams(temperature=0,max_tokens=n,stop_token_ids=[C.CALL_END] if mode=='tool' else None)
    tools=[C.Env().search] if mode=="tool" else None
    S=[]
    for r in rows:
        k=int(mode[3:]) if mode.startswith("rag") else 0
        p=tok.apply_chat_template(C.msgs(r["question"],"rag" if k else mode,k),tools=tools,add_generation_prompt=True,tokenize=True,return_dict=False)
        S.append(dict(id=r["id"],question=r["question"],gold=r["answer"],gold_titles=r["gold"],type=r["type"],p=p,c=[],turns=[],queries=[],env=C.Env(),seen=C.engine().titles(r["question"],k) if k else [],calls=0,bad=0,stop=None))
    for s in S: s['env'].reset(question=s['question'])
    live=S; turn=0
    while live:
        outs=llm.generate([dict(prompt_token_ids=s["p"]+s["c"]) for s in live],[sp(MAXC-len(s["c"])) for s in live],use_tqdm=False,**({"lora_request":lora} if lora else {}))
        nxt=[]
        for s,o in zip(live,outs):
            ids=list(o.outputs[0].token_ids); txt=tok.decode(ids,skip_special_tokens=True); assert mode!="tool" or C.CALL_END not in ids[:-1]; msg=parse_response(tok,ids,prefix=s["p"]+s["c"],tools=tools)
            s["c"]+=ids; s["turns"].append(dict(role="assistant",text=txt)); n,b=C.malformed(txt) if mode=="tool" else(0,0); s["calls"]+=n; s["bad"]+=b
            tc=msg.get("tool_calls") if mode=="tool" else None
            if not tc: s["stop"]="length" if o.outputs[0].finish_reason=="length" else "answered"; continue
            if turn>=C.MAX_TURNS: s["stop"]="out_of_turns"; continue
            res=[]
            for t in tc:
                f=t["function"]
                try:
                    if f["name"]!="search": raise ValueError(f"Tool {f['name']} not found.")
                    x=s["env"].search(**f["arguments"]); s["queries"].append(f["arguments"]["query"]); s["seen"]+=C.engine().titles(f["arguments"]["query"])
                except Exception as e: x=str({"error":str(e)})
                res.append(x); s["turns"].append(dict(role="tool",text=x))
            suf=tool_ids(tok,res)
            if len(s["c"])+len(suf)>=MAXC: s["stop"]="too_long"; continue
            s["c"]+=suf; nxt.append(s)
        live=nxt; turn+=1
    for s in S:
        last=s["turns"][-1]["text"] if s["turns"][-1]["role"]=="assistant" else ""
        a=C.answer_of(last); s["tagged"]=a is not None; s["answer"]=a if a is not None else last.strip()
        s["em"]=C.em(s["answer"],s["gold"]); s["f1"]=C.f1(s["answer"],s["gold"]); s["contains"]=s["gold"].lower() in last.lower(); s["searches"]=len(s["queries"]); s["both_gold_seen"]=set(s["gold_titles"])<=set(s["seen"])
        s.pop("env"); s["prompt_tokens"]=len(s.pop("p")); s["completion_tokens"]=len(s.pop("c"))
    return S
def summary(S):
    n=len(S); m=lambda k:round(sum(float(s[k]) for s in S)/n,4); c=sum(s["calls"] for s in S)
    return dict(n=n,em=m("em"),f1=m("f1"),contains=m("contains"),searches=m("searches"),no_search=round(sum(s["searches"]==0 for s in S)/n,3),calls_attempted=c,malformed_share=round(sum(s["bad"] for s in S)/c,4) if c else None,questions_with_malformed=sum(s["bad"]>0 for s in S),tagged=m("tagged"),both_gold_seen=m("both_gold_seen"),stops={k:sum(s["stop"]==k for s in S) for k in{s["stop"] for s in S}},completion_tokens=m("completion_tokens"))
if __name__=="__main__":
    split,name,modes=sys.argv[1:4]; ad=sys.argv[4] if len(sys.argv)>4 else None
    rows=json.load(open(C.D/f"{split}.json")); tok=add_response_schema(AutoTokenizer.from_pretrained(C.MODEL,revision=C.REV)); C.engine()
    llm=LLM(C.MODEL,revision=C.REV,dtype="bfloat16",gpu_memory_utilization=.5,max_model_len=4096,seed=0,enable_lora=bool(ad),max_lora_rank=64)
    for m in modes.split(","):
        t=time.time(); S=run(llm,tok,rows,m,LoRARequest("a",1,ad) if ad else None); r=summary(S); r["seconds"]=round(time.time()-t,1)
        json.dump(dict(summary=r,rows=S),open(f"out/{name}_{split}_{m}.json","w"),indent=1); print(name,split,m,json.dumps(r),flush=True)
    import os; sys.stdout.flush(); llm.llm_engine.engine_core.shutdown(timeout=10); os._exit(0)
