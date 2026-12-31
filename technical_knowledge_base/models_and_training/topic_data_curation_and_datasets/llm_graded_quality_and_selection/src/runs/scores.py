"""Lesson 8, GPU scores for every pool page (208,398), card 1, one hold.
 1. edu: HuggingFaceFW/fineweb-edu-classifier (rev 284663cb, Apache-2.0): its published score (a regression head trained on
    Llama-3-70B-Instruct grades) and the frozen body's last-layer [CLS] vector (= Snowflake-arctic-embed-m, frozen in its
    training), which our own student head is trained on. First 512 BERT tokens of each page, as the classifier does.
 2. ppl: sparrow trained on FineWeb rows (world run fineweb_s0, 160M tokens, saved weights) reads the first 1,024 tokens of
    each page; mean loss per token (nats) -> perplexity = exp(mean loss).
usage: scores.py edu|ppl   writes out/edu_scores.parquet + out/edu_emb.npy (float16), or out/ppl.parquet"""
import os, sys, time, numpy as np, torch, pyarrow as pa, pyarrow.parquet as pq
W = os.path.expanduser("~/tech_knowledge_base/technical_knowledge_base/models_and_training/topic_data_curation_and_datasets/src/world")
sys.path.insert(0, W)
OUT = os.path.expanduser("~/kb_data/data/l8/out")
pool = pq.read_table(os.path.join(OUT, "pool.parquet"), columns=["doc", "text"]).to_pandas()
if os.environ.get("LIMIT"): pool = pool.head(int(os.environ["LIMIT"])); OUT = os.environ["OUTW"]   # test mode
DEV = os.environ.get("DEV", "cuda")
what = sys.argv[1]; t0 = time.time()
torch.backends.cuda.matmul.allow_tf32 = True

if what == "edu":
    from transformers import AutoTokenizer, AutoModelForSequenceClassification
    M = "HuggingFaceFW/fineweb-edu-classifier"; REV = "284663cbb2dabf9bda30d8f8cc49601251ee1631"
    tok = AutoTokenizer.from_pretrained(M, revision=REV)
    model = AutoModelForSequenceClassification.from_pretrained(M, revision=REV, torch_dtype=torch.bfloat16).to(DEV).eval()
    enc = tok(pool.text.tolist(), truncation=True, max_length=512)["input_ids"]
    print("tokenized", round(time.time() - t0), "s", flush=True)
    order = np.argsort([len(e) for e in enc]); score = np.zeros(len(enc), np.float32); emb = np.zeros((len(enc), 768), np.float16)
    with torch.inference_mode():
        for b in range(0, len(order), 256):
            idx = order[b:b + 256]; L = max(len(enc[i]) for i in idx)
            x = torch.zeros(len(idx), L, dtype=torch.long); m = torch.zeros(len(idx), L, dtype=torch.long)
            for r, i in enumerate(idx): x[r, :len(enc[i])] = torch.tensor(enc[i]); m[r, :len(enc[i])] = 1
            o = model(input_ids=x.to(DEV), attention_mask=m.to(DEV), output_hidden_states=True)
            score[idx] = o.logits[:, 0].float().cpu().numpy(); emb[idx] = o.hidden_states[-1][:, 0].float().cpu().numpy().astype(np.float16)
    pq.write_table(pa.table({"doc": pool.doc.values, "edu_fw": score}), os.path.join(OUT, "edu_scores.parquet"))
    np.save(os.path.join(OUT, "edu_emb.npy"), emb)
elif what == "ppl":
    import tokenizer as TK
    from sparrow import Sparrow, SparrowConfig
    tk = TK.load()
    enc = [[TK.EOT] + e.ids[:1024] for e in tk.encode_batch(pool.text.tolist())]
    print("tokenized", round(time.time() - t0), "s", flush=True)
    model = Sparrow(SparrowConfig(layers=10, width=640, heads=10)).to(DEV)
    sd = torch.load(os.path.expanduser("~/kb_data/data/world/runs/fineweb_s0/model.pt"), map_location=DEV)
    model.load_state_dict({k: v.float() for k, v in sd.items()}); model.eval()
    order = np.argsort([len(e) for e in enc]); loss = np.full(len(enc), np.nan, np.float32); n = np.zeros(len(enc), np.int32)
    with torch.inference_mode():
        for b in range(0, len(order), 64):
            idx = order[b:b + 64]; L = max(len(enc[i]) for i in idx)
            x = torch.zeros(len(idx), L, dtype=torch.long); m = torch.zeros(len(idx), L - 1)
            for r, i in enumerate(idx): x[r, :len(enc[i])] = torch.tensor(enc[i]); m[r, :len(enc[i]) - 1] = 1
            x, m = x.to(DEV), m.to(DEV)
            with torch.autocast(DEV, torch.bfloat16):
                logits = model(x[:, :-1])
            nll = -torch.log_softmax(logits.float(), -1).gather(-1, x[:, 1:, None])[..., 0]
            s = (nll * m).sum(1) / m.sum(1).clamp(min=1)
            loss[idx] = s.cpu().numpy(); n[idx] = m.sum(1).cpu().numpy().astype(np.int32)
    pq.write_table(pa.table({"doc": pool.doc.values, "loss": loss, "n_scored": n}), os.path.join(OUT, "ppl.parquet"))
print("done", what, round(time.time() - t0), "s", flush=True)
