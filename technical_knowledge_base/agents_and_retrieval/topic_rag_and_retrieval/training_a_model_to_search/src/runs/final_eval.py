"""The one scoring of the 500 new questions. usage: final_eval.py run:step ..."""
import sys,os,json,traceback,common as C
sys.excepthook=lambda *a:(traceback.print_exception(*a),sys.stderr.flush(),sys.stdout.flush(),os._exit(1))
import evalrun as E
from vllm import LLM
from vllm.lora.request import LoRARequest
from transformers import AutoTokenizer
from trl.chat_template_utils import add_response_schema
rows=json.load(open(C.D/"final.json")); tok=add_response_schema(AutoTokenizer.from_pretrained(C.PATH_)); C.engine()
llm=LLM(C.PATH_,dtype="bfloat16",gpu_memory_utilization=.6,max_model_len=4096,seed=0,enable_lora=True,max_lora_rank=32)
J=[("base",m,None) for m in("none","rag3","rag6","tool")]
for i,a in enumerate(sys.argv[1:]):
    r,s=a.split(":"); J+=[(r,m,LoRARequest(r,i+1,f"ckpt/{r}/checkpoint-{s}")) for m in("tool","rag3","rag6")]
for n,m,l in J:
    f=f"out/final_{n}_{m}.json"
    if os.path.exists(f): print("already scored, not repeated:",f,flush=True); continue
    S=E.run(llm,tok,rows,m,l)
    for r in S:
        seen=set(); r["after_complete"]=0
        for q in r["queries"]: r["after_complete"]+=set(r["gold_titles"])<=seen; seen|=set(C.engine().titles(q))
        r["repeats"]=len(r["queries"])-len(set(q.lower() for q in r["queries"])); r["words"]=sum(len(q.split()) for q in r["queries"])
    json.dump(dict(summary=E.summary(S),rows=S),open(f,"w"),indent=1); print("FINAL",n,m,json.dumps(E.summary(S)),flush=True)
llm.llm_engine.engine_core.shutdown(timeout=10); sys.stdout.flush(); os._exit(0)
