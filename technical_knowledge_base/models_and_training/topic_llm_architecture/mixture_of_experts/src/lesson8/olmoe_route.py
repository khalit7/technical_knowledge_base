"""olmoe_route.py: which experts OLMoE-1B-7B picks for news articles on four topics (card 0, bf16).
Model: allenai/OLMoE-1B-7B-0924 (base), revision 6d84c48581ece794365f2b8e9cfb043c68ade9c5: 16 layers, 64 experts per layer, 8 used per token.
Texts: AG News test split (fancyzhx/ag_news, revision eb185aade064a813bc0b7f42de02595523103ca4), the first 500 articles of each topic
(World, Sports, Business, Sci/Tech), each article on its own (no batch mixing: padding on the right is masked out and its rows dropped).
For every token of every article and every layer it keeps the router's 8 chosen experts, in order of score (a hook on each layer's router).
-> ~/kb_data/llm_architecture/l8/olmoe_route.npz (token ids, article, topic, chosen experts (tokens, 16, 8)); out/olmoe_route_meta.json"""
import json, os, time
import numpy as np, pyarrow.parquet as pq, torch
from transformers import AutoModelForCausalLM, AutoTokenizer
H = os.path.dirname(os.path.abspath(__file__)); BIG = os.path.expanduser("~/kb_data/llm_architecture/l8")
M = os.path.join(BIG, "olmoe"); PER = 500
tb = pq.read_table(os.path.join(BIG, "data/data/test-00000-of-00001.parquet")).to_pydict()
names = ["World", "Sports", "Business", "Sci/Tech"]
docs = [(t, lab) for lab in range(4) for t in [x for x, y in zip(tb["text"], tb["label"]) if y == lab][:PER]]
tok = AutoTokenizer.from_pretrained(M)
m = AutoModelForCausalLM.from_pretrained(M, dtype=torch.bfloat16).to("cuda").eval()
cap = {}
for i, l in enumerate(m.model.layers):
    l.mlp.gate.register_forward_hook(lambda mod, inp, out, i=i: cap.__setitem__(i, out[0].float().topk(8, -1).indices.to(torch.int8).cpu()))
ids_all, doc_all, top_all = [], [], []
t0 = time.time(); B = 32
with torch.no_grad():
    for b0 in range(0, len(docs), B):
        chunk = docs[b0:b0 + B]
        enc = tok([d[0] for d in chunk], return_tensors="pt", padding=True, padding_side="right", truncation=True, max_length=256)
        m(input_ids=enc.input_ids.cuda(), attention_mask=enc.attention_mask.cuda())
        T = enc.input_ids.shape[1]
        tops = torch.stack([cap[i].view(len(chunk), T, 8) for i in range(len(m.model.layers))], 2)  # (b, T, 16, 8)
        for j in range(len(chunk)):
            n = int(enc.attention_mask[j].sum())
            ids_all.append(enc.input_ids[j, :n].numpy()); doc_all.append(np.full(n, b0 + j)); top_all.append(tops[j, :n].numpy())
ids = np.concatenate(ids_all); doc = np.concatenate(doc_all); top = np.concatenate(top_all)
topic = np.array([docs[d][1] for d in doc])
np.savez_compressed(os.path.join(BIG, "olmoe_route.npz"), ids=ids, doc=doc, topic=topic, top=top)
meta = dict(model="allenai/OLMoE-1B-7B-0924", revision="6d84c48581ece794365f2b8e9cfb043c68ade9c5", dtype="bfloat16",
            data="fancyzhx/ag_news test", data_revision="eb185aade064a813bc0b7f42de02595523103ca4", topics=names, per_topic=PER,
            articles=len(docs), tokens=int(len(ids)), seconds=round(time.time() - t0, 1), gpu=torch.cuda.get_device_name(), torch=torch.__version__)
os.makedirs(os.path.join(H, "out"), exist_ok=True); json.dump(meta, open(os.path.join(H, "out/olmoe_route_meta.json"), "w"), indent=1); print(meta)
