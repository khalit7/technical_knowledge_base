"""Step 1. Downloads the world's data and models at fixed revisions, checks every sha256, and writes sources.json.
Data goes to $RAGW/raw (default ~/kb_data/rag/world/raw), models to the ordinary Hugging Face cache.
Usage: $P fetch.py            (all; what is already there is only checked again)"""
import hashlib, json, os, shutil, tarfile, urllib.request
os.environ['HF_HUB_DISABLE_TELEMETRY'] = '1'
from huggingface_hub import hf_hub_download, snapshot_download
HERE = os.path.dirname(os.path.abspath(__file__)); W = os.path.expanduser(os.environ.get('RAGW', '~/kb_data/rag/world')); RAW = f'{W}/raw'
BEIR_LIC = 'CC BY-SA 4.0 (BEIR card on Hugging Face)'
DATA = [   # (repo, revision, file, saved as, sha256)
 ('BeIR/scifact', 'b3b5335604bf5ee3c4447671af975ea25143d4f5', 'corpus/corpus-00000-of-00001.parquet', 'scifact/corpus.parquet', '243324b35f03d82bd6d98a5f575966876e86cad7ce16e5333a35b1b793dc4f45', BEIR_LIC),
 ('BeIR/scifact', 'b3b5335604bf5ee3c4447671af975ea25143d4f5', 'queries/queries-00000-of-00001.parquet', 'scifact/queries.parquet', '1c37956c5dc8b810b60302323c24d1a9e79e26411ba8f5ad9d0888642e2a9034', BEIR_LIC),
 ('BeIR/scifact-qrels', '2938d17dc3b09882fdb8c12bbbe2e2dc0e75a029', 'test.tsv', 'scifact/test.tsv', '0864bb985e0ca2367ba217977e72004d549054b2b06666ed9d4825ac7c21284c', BEIR_LIC),
 ('BeIR/scifact-qrels', '2938d17dc3b09882fdb8c12bbbe2e2dc0e75a029', 'train.tsv', 'scifact/train.tsv', 'a53f2114831916c096b6c37d9e54da68cef4efdcdbd5ed46533601af972acf1d', BEIR_LIC),
 ('BeIR/nfcorpus', 'b5026a0e96e8a7ac4f95f482a596389289d46269', 'corpus/corpus-00000-of-00001.parquet', 'nfcorpus/corpus.parquet', 'f2a1c0b570a5efdf23cfa36f5e573d062cc113c6e7251e22c69b323a33ea895e', BEIR_LIC),
 ('BeIR/nfcorpus', 'b5026a0e96e8a7ac4f95f482a596389289d46269', 'queries/queries-00000-of-00001.parquet', 'nfcorpus/queries.parquet', 'edd2b878b8130fb3b5e3c4b9428ddc1e67fbd6eedf8ae099fca3b87838ba6b29', BEIR_LIC),
 ('BeIR/nfcorpus-qrels', 'a451b3b26d3ae1358f259c1a3a4dd61fcea35a65', 'test.tsv', 'nfcorpus/test.tsv', 'f8fba6ef3d4dd9c3a242a8ba4ae38276fc3622fce7dcbae764766d564542fd2a', BEIR_LIC),
 ('BeIR/nfcorpus-qrels', 'a451b3b26d3ae1358f259c1a3a4dd61fcea35a65', 'dev.tsv', 'nfcorpus/dev.tsv', 'b1d38b5e8f78c4a5820bce2b7ec2db54911d7690dc601e76811846b211180bd8', BEIR_LIC),
 ('BeIR/nfcorpus-qrels', 'a451b3b26d3ae1358f259c1a3a4dd61fcea35a65', 'train.tsv', 'nfcorpus/train.tsv', '6336b80f9bffc4f063f3aa450047ad35c0b7c534efe4a6ba35e16dbace047f6a', BEIR_LIC),
 ('allenai/qasper', '06806e4608976fc2fac0a090ac425d5b2b29caf4', 'qasper/validation/0000.parquet', 'qasper/validation.parquet', '089781b91c337d348dd9e8b57cc8adc100ed2d9cab84a6127402bcccf1559222', 'CC BY 4.0'),
 ('hotpotqa/hotpot_qa', '1908d6afbbead072334abe2965f91bd2709910ab', 'distractor/validation-00000-of-00001.parquet', 'hotpotqa/distractor_validation.parquet', 'c20b638ca82b21d04fe12e14ff417ad05153d4d215a65de54497fca4e972f7c6', 'CC BY-SA 4.0'),
]
RELEASE = ('https://scifact.s3-us-west-2.amazonaws.com/release/latest/data.tar.gz', 'scifact/release.tar.gz', '11c621288d41ac144d29b13b0f8503b3820b7d6e8b1f6ff24dff335c196d76be',
           'claims and evidence CC BY 4.0, abstracts ODC-By 1.0 (LICENSE.md of github.com/allenai/scifact, read 2026-12-23)')
MODELS = [
 ('sentence-transformers/all-MiniLM-L6-v2', '1110a243fdf4706b3f48f1d95db1a4f5529b4d41', 'Apache 2.0'),
 ('BAAI/bge-small-en-v1.5', '5c38ec7c405ec4b44b94cc5a9bb96e735b38267a', 'MIT'),
 ('Qwen/Qwen3-Embedding-0.6B', '97b0c614be4d77ee51c0cef4e5f07c00f9eb65b3', 'Apache 2.0'),
 ('cross-encoder/ms-marco-MiniLM-L6-v2', '233902d25c440f23af6f7d6e94d2946bac0bee0a', 'Apache 2.0'),
 ('Qwen/Qwen3-Reranker-0.6B', 'e61197ed45024b0ed8a2d74b80b4d909f1255473', 'Apache 2.0'),
 ('Qwen/Qwen2.5-7B-Instruct', None, 'Apache 2.0'),          # already in the cache (lesson 11 of the evaluation course used it); the revision found there is recorded
]
def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 22), b''): h.update(b)
    return h.hexdigest()
def check(p, want):
    got = sha(p)
    if got != want: raise SystemExit(f'{p}: sha256 {got}, expected {want}')
    return got
out = {'data': [], 'models': []}
for repo, rev, name, to, want, lic in DATA:
    p = f'{RAW}/{to}'; os.makedirs(os.path.dirname(p), exist_ok=True)
    if not os.path.exists(p): shutil.copyfile(hf_hub_download(repo, name, revision=rev, repo_type='dataset'), p)
    out['data'].append({'file': to, 'from': f'https://huggingface.co/datasets/{repo}', 'revision': rev, 'path': name, 'bytes': os.path.getsize(p), 'sha256': check(p, want), 'licence': lic}); print('ok', to, flush=True)
url, to, want, lic = RELEASE; p = f'{RAW}/{to}'
if not os.path.exists(p): urllib.request.urlretrieve(url, p)
out['data'].append({'file': to, 'from': url, 'bytes': os.path.getsize(p), 'sha256': check(p, want), 'licence': lic})
with tarfile.open(p) as t: t.extractall(f'{RAW}/scifact/release', filter='data')
for f in ('claims_dev', 'claims_train', 'corpus'):
    assert os.path.exists(f'{RAW}/scifact/release/data/{f}.jsonl'), f
for repo, rev, lic in MODELS:
    d = snapshot_download(repo, revision=rev, local_files_only=rev is None, allow_patterns=['*.json', '*.txt', '*.safetensors', '*.model', '*.jinja', '1_Pooling/*'], ignore_patterns=['onnx/*', 'openvino/*'])
    w = sorted(f for f in os.listdir(d) if f.endswith('.safetensors'))
    assert w, repo
    out['models'].append({'repo': repo, 'revision': os.path.basename(d), 'licence': lic, 'weights': [{'file': f, 'bytes': os.path.getsize(f'{d}/{f}'), 'sha256': sha(f'{d}/{f}')} for f in w]}); print('ok', repo, flush=True)
json.dump(out, open(f'{HERE}/sources.json', 'w'), indent=1); print('sources.json', len(out['data']), 'data files,', len(out['models']), 'models')
