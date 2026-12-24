"""The graph's pieces. extract <scifact|hotpot> [n]: one call for each text (server of gpu.sh), kept in <BIG>/gen/triples.<library>.jsonl, a restart goes on where it stopped."""
import json, os, re, sys, time, threading, collections
HERE = os.path.dirname(os.path.abspath(__file__)); T = os.path.abspath(HERE + '/../../..'); sys.path[:0] = [T + '/src/world']; sys.path.append(os.path.expanduser('~/kb_data/rag/l17/lib'))
import ragw as W
BIG = os.path.expanduser('~/kb_data/rag/l17')
PROMPT = """Read the text and write down which things it speaks of and how they are related.
Write one relation on each line, in this form:
thing | relation | thing

A thing is a short name of one to five words: a person, a place, a work, a disease, a substance, a gene, a group of patients. Write its full name, as in the title or where it is first named, never "it", "the study" or a bare abbreviation. The relation is a few words. Two things in one phrase become two lines. Each line must be true and clear by itself, for somebody who has not read the text. Write only what the text says, at most {n} lines, the most important first.

Example. Text: Lornfield House. Lornfield House is a school in Tarrow, a town in Uplandshire. In 2012 its pupils tested bergamot oil (BO) on mice: BO lowered blood pressure, but did not change body weight.
Lornfield House | is a school in | Tarrow
Tarrow | is a town in | Uplandshire
bergamot oil | lowers in mice | blood pressure
bergamot oil | does not change in mice | body weight

Text: {text}"""
LIMIT = {'scifact': 12, 'hotpot': 8, 'v1test': 12}
def texts(name): return {i: f"{d['title'].rstrip('.')}. {d['text']}" for i, d in W.scifact().docs.items()} if name == 'scifact' else {r['id']: f"{r['title']}: {r['text']}" for r in W.jsonl(os.path.expanduser('~/kb_data/rag/l14/hotpot_library.jsonl'))}
def client():
    from openai import OpenAI
    return OpenAI(base_url='http://localhost:8017/v1', api_key='none', timeout=600)
def call(c, prompt, max_tokens): r = c.chat.completions.create(model='wren', messages=[{'role': 'user', 'content': prompt}], temperature=0, max_tokens=max_tokens); return {'text': r.choices[0].message.content or '', 'read': r.usage.prompt_tokens, 'written': r.usage.completion_tokens, 'finish': r.choices[0].finish_reason}
def many(jobs, max_tokens, workers=256):
    """[(key, prompt)] -> {key: reply}, side by side"""
    from concurrent.futures import ThreadPoolExecutor
    c = client()
    with ThreadPoolExecutor(workers) as ex: return dict(ex.map(lambda j: (j[0], call(c, j[1], max_tokens)), jobs))
def parse(text, finish='stop'):
    """the lines with exactly three filled parts; a line cut off by the limit is dropped; the same line twice counts once"""
    L = text.strip().split('\n'); L = L[:-1] if finish == 'length' else L; out = []
    for l in L:
        p = [x.strip(' .*-`"') if i != 1 else x.strip() for i, x in enumerate(re.sub(r'^\s*(\d+[.)]|[-*])\s+', '', l).split('|'))]
        if len(p) == 3 and all(p) and p[0].lower() != p[2].lower() and p != ['thing', 'relation', 'thing'] and p not in out: out.append(p)
    return out
def extract(name, n=None):
    f = f'{BIG}/gen/triples.{name}.jsonl'; have = {json.loads(l)['id'] for l in open(f)} if os.path.exists(f) else set(); D = texts(name); todo = [i for i in list(D)[:n] if i not in have]; t0 = time.time(); read = wrote = 0; c = client(); lock = threading.Lock()
    from concurrent.futures import ThreadPoolExecutor
    with open(f, 'a') as out:
        def go(i):
            nonlocal read, wrote; r = call(c, PROMPT.format(n=LIMIT[name], text=D[i]), 60 * LIMIT[name] // 2)
            with lock: out.write(json.dumps({'id': i, **r}, ensure_ascii=False) + '\n'); read += r['read']; wrote += r['written']
        with ThreadPoolExecutor(320) as ex: list(ex.map(go, todo))
    s = time.time() - t0; o = {'texts': len(todo), 'seconds': round(s, 1), 'read': read, 'written': wrote, 'when': time.strftime('%Y-%m-%d %H:%M')}; print(name, o, flush=True); g = f'{BIG}/gen/extract_time.jsonl'; open(g, 'a').write(json.dumps({'library': name, **o}) + '\n')
def load(name): return {r['id']: parse(r['text'], r['finish']) for r in W.jsonl(f'{BIG}/gen/triples.{name}.jsonl')}
if __name__ == '__main__': assert sys.argv[1] == 'extract'; extract(sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else None)
