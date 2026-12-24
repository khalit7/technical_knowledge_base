"""Step 2e. Search without reading: ColQwen3.5-4.5B-v3 turns each page's picture into many vectors (about one per patch) and each question into one per token; MaxSim ranks the 148 test pages.
Then the same page vectors averaged to one (and the question's too): what one vector per page keeps. This is an average of vectors trained to be used apart, not a model trained for one vector.
GPU. Writes page_image.json. Run with ~/kb_data/rag/venv (sentence-transformers 6.3)."""
import os, time
os.environ.setdefault('HF_HUB_OFFLINE', '1')
import torch
from PIL import Image
from sentence_transformers import MultiVectorEncoder
from huggingface_hub import hf_hub_download
from common import *
REPO, REV = 'vllm/colqwen3.5-4.5B-v3', '46b8abd37fca68a1d9404748d4ee0970b17da3d9'
P = [p for p in load('pages.json') if p['set'] == 'test']; Q = [(p['id'], q) for p in P for q in p['questions']]
m = MultiVectorEncoder(REPO, revision=REV, device='cuda', model_kwargs={'dtype': torch.bfloat16, 'attn_implementation': 'sdpa'})
# offline, the repository's named template is not loaded and its name would be encoded in place of every question: read it from the file, and check
m[0].processing_kwargs = {}; m[0].processor.chat_template = open(hf_hub_download(REPO, 'additional_chat_templates/sentence_transformers.jinja', revision=REV)).read()
out = {'model': REPO, 'revision': REV}
def pic(p, v): im = Image.open(path(f'png/{v}/{p["id"]}.png')).convert('RGB'); s = 1540 / max(im.size); return im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
enc = lambda f, x: [torch.as_tensor(e).float().cuda() for e in f(x, batch_size=1, show_progress_bar=False)]
seen = lambda x, task: m[0].processor.tokenizer.decode(m.preprocess(x, prompt='', task=task)['input_ids'][0])
assert Q[0][1]['question'] in seen([Q[0][1]['question']], 'query') and '<|image_pad|><|image_pad|>' in seen([pic(P[0], 'digital')], 'document')
qv = enc(m.encode_query, [q['question'] for _, q in Q]); unit = torch.nn.functional.normalize
for v in VERSIONS:
    enc(m.encode_document, [pic(P[0], v)]); t = time.perf_counter(); dv = enc(m.encode_document, [pic(p, v) for p in P]); sec = (time.perf_counter() - t) / len(P)
    many = torch.stack([torch.stack([(a @ d.T).max(1).values.sum() for d in dv]) for a in qv]); one = unit(torch.stack([a.mean(0) for a in qv]), dim=-1) @ unit(torch.stack([d.mean(0) for d in dv]), dim=-1).T
    r = {'seconds per page': round(sec, 3), 'vectors per page, median': sorted(len(d) for d in dv)[len(dv) // 2], 'numbers per vector': dv[0].shape[1], 'vectors per question, median': sorted(len(a) for a in qv)[len(qv) // 2]}
    for n, S in (('many', many), ('one', one)):
        top = S.argsort(1, descending=True)[:, :10].tolist(); r[n] = {q['id']: [P[j]['id'] for j in t] for (_, q), t in zip(Q, top)}; f = [r[n][q['id']] for _, q in Q]; print(v, n, 'first', sum(a[0] == i for a, (i, _) in zip(f, Q)), 'in three', sum(i in a[:3] for a, (i, _) in zip(f, Q)), 'of', len(Q), flush=True)
    out[v] = r; print({k: x for k, x in r.items() if k not in ('many', 'one')})
save('page_image.json', out)
