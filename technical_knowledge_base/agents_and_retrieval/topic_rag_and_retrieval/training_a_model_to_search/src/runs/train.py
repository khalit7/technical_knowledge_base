"""GRPO with a search tool (TRL). usage: train.py <run name> <max steps> <minutes for this hold> [seed] [coverage weight] [adapter to start from]
Saves a checkpoint and stops cleanly when the hold's time is up; run again to resume."""
import traceback,os,sys,json,time,re,glob,torch
T0=time.time(); run,MAXS,MIN=sys.argv[1],int(sys.argv[2]),float(sys.argv[3]); LR=1e-4; A=sys.argv[4:]; SEED=int(A[0]) if A else 15; COV=float(A[1]) if len(A)>1 else 0.; INIT=A[2] if len(A)>2 else None
import common as C
sys.excepthook=lambda *a:(traceback.print_exception(*a),sys.stderr.flush(),sys.stdout.flush(),os._exit(1))
from datasets import Dataset
from transformers import AutoTokenizer,TrainerCallback
from peft import LoraConfig
from trl import GRPOConfig,GRPOTrainer
MICRO=int(os.environ.get("MICRO","8")); G,Q=8,18; assert MICRO==8 or G*Q%MICRO==0                       # 18 questions x 8 rollouts = 144 rollouts per step (as DAVID-GRPO)
rows=json.load(open(C.D/"train.json")); C.engine()
ds=Dataset.from_list([dict(prompt=C.msgs(r["question"],"tool"),question=r["question"],gold=r["answer"],titles=r["gold"],qid=r["id"]) for r in rows])
os.makedirs(f"out/{run}",exist_ok=True); STATE=dict(step=0)
def text_of(m):
    t=m.get("content") or ""
    return t+"".join("\n<tool_call>\n"+json.dumps(c["function"])+"\n</tool_call>" for c in (m.get("tool_calls") or []))
def coverage(comp,titles):
    qs=[c["function"]["arguments"].get("query") for m in comp for c in (m.get("tool_calls") or []) if m["role"]=="assistant" and c["function"]["name"]=="search"]
    ran=sum(m["role"]=="tool" for m in comp)     # a call written after the last turn never ran
    qs=[q for q in qs[:ran] if isinstance(q,str) and q.strip()][:C.MAX_SEARCHES]; seen=set(); useless=0
    for q in qs: useless+=set(titles)<=seen; seen|=set(C.engine().titles(q))
    return dict(coverage=len(seen&set(titles))/len(titles),queries=qs,after_complete=useless)
def judge(comp,gold,titles):
    last=comp[-1]; a=C.answer_of(last.get("content") or "") if last["role"]=="assistant" and not last.get("tool_calls") else None
    n=b=0
    for m in comp:
        if m["role"]=="assistant": x,y=C.malformed(text_of(m)); n+=x; b+=y
    searches=sum(m["role"]=="tool" and "'error'" not in m["content"][:12] for m in comp)
    f=C.f1(a,gold) if a else 0.; e=C.em(a,gold) if a else 0.
    v=coverage(comp,titles)
    return dict(**v,answer=a,f1=f,em=e,tagged=a is not None,calls=n,bad=b,searches=searches,reward=f+.1*(a is not None and b==0)+COV*v['coverage'])
def reward(prompts,completions,gold,titles,qid,trainer_state,**k):
    J=[judge(c,g,t) for c,g,t in zip(completions,gold,titles)]; n=len(J); mean=lambda k:sum(float(j[k]) for j in J)/n; c=sum(j["calls"] for j in J)
    rec=dict(step=trainer_state.global_step,n=n,reward=mean("reward"),f1=mean("f1"),em=mean("em"),searches=mean("searches"),two_plus=sum(j["searches"]>1 for j in J)/n,coverage=mean("coverage"),after_complete=mean("after_complete"),query_words=sum(len(q.split()) for j in J for q in j["queries"])/max(1,sum(len(j["queries"]) for j in J)),no_search=sum(j["searches"]==0 for j in J)/n,valid_call=1-sum(j["bad"] for j in J)/c if c else None,tagged=mean("tagged"),t=round(time.time()-T0,1),clock=time.strftime("%H:%M:%S"))
    open(f"out/{run}/steps.jsonl","a").write(json.dumps(rec)+"\n"); print(rec,flush=True)
    with open(f"out/{run}/rollouts.jsonl","a") as f:
        for i,(j,c_,g,q) in enumerate(zip(J,completions,gold,qid)):
            f.write(json.dumps(dict(step=rec["step"],qid=q,gold=g,**j,turns=[dict(role=m["role"],text=text_of(m)) for m in c_] if i<16 else None))+"\n")
    return [j["reward"] for j in J]
class Tr(GRPOTrainer):
    def _get_tool_suffix_ids(s,m): return [C.IM_END]+super()._get_tool_suffix_ids(m)   # the harness closes the message it cut; masked with the tool result
    def _generate_and_score_completions(s,inputs):
        t=time.time(); out=super()._generate_and_score_completions(inputs); torch.cuda.synchronize(); s.gen_s=time.time()-t
        if s.state.global_step==0 or not os.path.exists(f"out/{run}/batch0.pt"):
            torch.save(dict(inputs=[dict(qid=i["qid"],gold=i["gold"],question=i["prompt"][-1]["content"]) for i in inputs],out={k:v.cpu() if torch.is_tensor(v) else None for k,v in out.items()}),f"out/{run}/batch0.pt")
        return out
class CB(TrainerCallback):
    def on_step_begin(s,a,st,c,**k): s.t=time.time()
    def on_step_end(s,a,st,c,**k):
        dt=time.time()-s.t; free,tot=torch.cuda.mem_get_info()
        open(f"out/{run}/time.jsonl","a").write(json.dumps(dict(step=st.global_step,step_s=round(dt,1),rollout_s=round(tr.gen_s,1),train_s=round(dt-tr.gen_s,1),card_used_gb=round((tot-free)/2**30,2),torch_peak_gb=round(torch.cuda.max_memory_allocated()/2**30,2)))+"\n")
        if time.time()-T0>MIN*60-1.5*dt-20: c.should_save=c.should_training_stop=True
        return c
    def on_log(s,a,st,c,logs=None,**k): open(f"out/{run}/trl.jsonl","a").write(json.dumps(dict(step=st.global_step,**(logs or {})))+"\n")
cfg=GRPOConfig(output_dir=f"ckpt/{run}",per_device_train_batch_size=MICRO,gradient_accumulation_steps=G*Q//MICRO,steps_per_generation=G*Q//MICRO,num_generations=G,
  max_steps=MAXS,learning_rate=LR,lr_scheduler_type="constant_with_warmup",warmup_steps=5,max_grad_norm=1.0,bf16=True,gradient_checkpointing=os.environ.get("GC","1")=="1",
  max_completion_length=C.MAXC,generation_kwargs=dict(stop_token_ids=[C.CALL_END]),max_tool_calling_iterations=C.MAX_TURNS,temperature=1.0,use_vllm=True,vllm_mode="colocate",vllm_gpu_memory_utilization=.3,vllm_max_model_length=4096,
  model_init_kwargs=dict(dtype=torch.bfloat16),save_steps=25,save_total_limit=None,logging_steps=1,report_to="none",seed=SEED,remove_unused_columns=False)
tok=AutoTokenizer.from_pretrained(C.PATH_)
cb=CB(); tr=Tr(model=C.PATH_,args=cfg,processing_class=tok,reward_funcs=reward,train_dataset=ds,environment_factory=C.Env,peft_config=LoraConfig(r=32,lora_alpha=64,target_modules="all-linear",task_type="CAUSAL_LM"),callbacks=[cb])
json.dump(cfg.to_dict(),open(f"out/{run}/config.json","w"),indent=1,default=str)
if INIT:                                   # start from the supervised adapter (same LoRA shape), trainable
    from safetensors.torch import load_file; from peft import set_peft_model_state_dict
    print(set_peft_model_state_dict(tr.model,load_file(INIT+"/adapter_model.safetensors")).unexpected_keys,flush=True)
ck=glob.glob(f"ckpt/{run}/checkpoint-*"); tr.train(resume_from_checkpoint=bool(ck)); print("HOLD ENDS at step",tr.state.global_step,flush=True)
sys.stdout.flush(); os._exit(0)
