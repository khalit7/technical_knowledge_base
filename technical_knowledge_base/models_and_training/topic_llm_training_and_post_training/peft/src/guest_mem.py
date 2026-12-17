"""guest_mem.py: the memory win on the course's guest model, Qwen2.5-0.5B-Instruct (494,032,768 weights; the world's
README, The guest model). Full fine-tuning, LoRA and QLoRA, one training step each, peak GPU memory measured.

  ~/kb_data/llm_training/l9/venv/bin/python guest_mem.py            # every setting, each in its own process
  (its own environment: torch 2.15.0, transformers 5.27.1, peft 0.22.0, bitsandbytes 0.51.0, accelerate 1.16.0)

Settings, the same step for all (AdamW, betas (0.9, 0.95), learning rate 1e-5, random token ids as input and target,
matrix multiplications in bf16):
  full   every weight trained: fp32 weights (the master weights) under bf16 autocast, fp32 gradients and AdamW state
  lora   the base frozen in bf16; LoRA rank 16, alpha 16, on all seven linear matrices of every block (q, k, v, o,
         gate, up, down), adapters in fp32 (PEFT's default), bf16 autocast
  qlora  the base's linear weights frozen in 4-bit NF4 with double quantization (bitsandbytes), embeddings and norms
         in bf16; the same adapter
Batches of 1 and 4 sequences of 512 tokens. Measured: torch.cuda.memory_allocated after the third step (what stays
between steps: weights, optimiser state; gradients freed by zero_grad(set_to_none=True)) and the peak during the
fourth step (torch.cuda.max_memory_allocated), and the time of steps 3 to 6 (rough: shared machine).
Writes out/guest_mem.json.
"""
import json, os, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
MODEL, REV = "Qwen/Qwen2.5-0.5B-Instruct", "7ae557604adf67be50417f59c2c2f167def9a775"


def one(mode, batch, seq=512):
    import torch
    from transformers import AutoModelForCausalLM, BitsAndBytesConfig
    torch.manual_seed(0)
    torch.backends.cuda.matmul.allow_tf32 = False
    dev = "cuda"
    kw = dict(revision=REV, local_files_only=True)
    if mode == "full":
        model = AutoModelForCausalLM.from_pretrained(MODEL, dtype=torch.float32, **kw).to(dev)
    elif mode == "lora":
        model = AutoModelForCausalLM.from_pretrained(MODEL, dtype=torch.bfloat16, **kw).to(dev)
    else:
        q = BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_quant_type="nf4", bnb_4bit_use_double_quant=True,
                               bnb_4bit_compute_dtype=torch.bfloat16)
        model = AutoModelForCausalLM.from_pretrained(MODEL, quantization_config=q, dtype=torch.bfloat16, device_map={"": 0}, **kw)
    n_all = sum(p.numel() for p in model.parameters())
    weights_gb = torch.cuda.memory_allocated() / 1e9
    if mode != "full":
        from peft import LoraConfig, get_peft_model
        cfg = LoraConfig(r=16, lora_alpha=16, lora_dropout=0.0, bias="none", task_type="CAUSAL_LM",
                         target_modules=["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"])
        model = get_peft_model(model, cfg)
    model.config.use_cache = False
    model.train()
    params = [p for p in model.parameters() if p.requires_grad]
    trainable = sum(p.numel() for p in params)
    adapter_dtype = str(params[0].dtype)
    opt = torch.optim.AdamW(params, lr=1e-5, betas=(0.9, 0.95), weight_decay=0.0)
    g = torch.Generator().manual_seed(0)
    x = torch.randint(0, 151000, (batch, seq), generator=g).to(dev)
    times, res = [], {}
    for step in range(6):
        if step == 3:
            torch.cuda.synchronize(); torch.cuda.reset_peak_memory_stats()
        torch.cuda.synchronize(); t0 = time.time()
        with torch.autocast("cuda", dtype=torch.bfloat16):
            loss = model(input_ids=x, labels=x).loss
        loss.backward()
        opt.step(); opt.zero_grad(set_to_none=True)
        torch.cuda.synchronize(); times.append(time.time() - t0)
        if step == 2:
            res["between_steps_gb"] = torch.cuda.memory_allocated() / 1e9
        if step == 3:
            res["peak_gb"] = torch.cuda.max_memory_allocated() / 1e9
    opt_bytes = sum(t.numel() * t.element_size() for st in opt.state.values() for t in st.values() if torch.is_tensor(t) and t.dim() > 0)
    res.update(mode=mode, batch=batch, seq=seq, params_counted=n_all, trainable=trainable, adapter_dtype=adapter_dtype,
               weights_loaded_gb=weights_gb, opt_state_gb=opt_bytes / 1e9, step_s=sorted(times[2:])[1:3],
               loss=float(loss), torch=torch.__version__)
    print(json.dumps(res), flush=True)


def main():
    if len(sys.argv) > 1:
        one(sys.argv[1], int(sys.argv[2])); return
    rows = []
    for batch in (1, 4):
        for mode in ("full", "lora", "qlora"):
            r = subprocess.run([sys.executable, "-u", __file__, mode, str(batch)], capture_output=True, text=True)
            line = [l for l in r.stdout.splitlines() if l.startswith("{")]
            if not line:
                print(mode, batch, "FAILED", r.stderr[-3000:], flush=True); continue
            rows.append(json.loads(line[-1])); print(line[-1], flush=True)
    import importlib.metadata as md
    vers = {k: md.version(k) for k in ("torch", "transformers", "peft", "bitsandbytes", "accelerate")}
    json.dump({"model": MODEL, "revision": REV, "versions": vers, "rows": rows}, open(os.path.join(HERE, "out", "guest_mem.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
