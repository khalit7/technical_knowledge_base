"""PLAN_C.txt: one search by the question, top 12. Writes out/final_<run>_rag12.json once."""
import sys,os,json,traceback,common as C
sys.excepthook=lambda *a:(traceback.print_exception(*a),sys.stderr.flush(),sys.stdout.flush(),os._exit(1))
import evalrun as E
from vllm import LLM
from vllm.lora.request import LoRARequest
from transformers import AutoTokenizer
from trl.chat_template_utils import add_response_schema
rows=json.load(open(C.D/"final.json")); tok=add_response_schema(AutoTokenizer.from_pretrained(C.PATH_)); C.engine()
J=[("base",None),("b1",LoRARequest("b1",1,"ckpt/b1/checkpoint-150")),("p1",LoRARequest("p1",2,"ckpt/p1/checkpoint-250"))]
llm=LLM(C.PATH_,dtype="bfloat16",gpu_memory_utilization=.6,max_model_len=8192,seed=0,enable_lora=True,max_lora_rank=32)
for n,l in J:
    f=f"out/final_{n}_rag12.json"; assert not os.path.exists(f),f
    S=E.run(llm,tok,rows,"rag12",l)
    assert all(r["prompt_tokens"]<8192-600 for r in S)
    json.dump(dict(summary=E.summary(S),rows=S),open(f,"w"),indent=1); print("FINAL",n,"rag12",json.dumps(E.summary(S)),"max prompt",max(r["prompt_tokens"] for r in S),flush=True)
llm.llm_engine.engine_core.shutdown(timeout=10); sys.stdout.flush(); os._exit(0)
