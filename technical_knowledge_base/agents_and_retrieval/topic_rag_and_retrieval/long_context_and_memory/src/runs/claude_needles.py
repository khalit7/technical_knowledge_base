"""Part A4: Claude Sonnet 5.6 on the questions without shared words, through `claude -p` (no tools, a neutral system prompt). One call for each question; every answer is kept by the hash of its prompt.
Usage: python3 -B claude_needles.py [--limit N]"""
import concurrent.futures as cf, hashlib, json, os, subprocess, sys, threading, time
BIG = os.path.expanduser('~/kb_data/rag/l16'); KEEP = f'{BIG}/claude_cache.jsonl'; CWD = f'{BIG}/empty'; os.makedirs(CWD, exist_ok=True); MODEL = 'claude-sonnet-5-6'; SYSTEM = 'You answer questions about the text you are given.'; LOCK = threading.Lock()
sha = lambda p, s=SYSTEM: hashlib.sha256(f'{MODEL}\n{s}\n{p}'.encode()).hexdigest()
def kept(): return {j['sha']: j for j in map(json.loads, open(KEEP))} if os.path.exists(KEEP) else {}
def call(prompt, system=SYSTEM, note=''):
    k = kept().get(sha(prompt, system))
    if k: return k
    assert len(kept()) < 150, 'budget of 150 calls used up'
    t = time.time(); r = subprocess.run(['claude', '-p', '--model', MODEL, '--safe-mode', '--tools', '', '--strict-mcp-config', '--no-session-persistence', '--system-prompt', system, '--output-format', 'json'], input=prompt, cwd=CWD, capture_output=True, text=True, timeout=600)
    o = json.loads(r.stdout); assert not o.get('is_error'), o; u = o.get('usage', {})
    j = {'sha': sha(prompt, system), 'note': note, 'answer': o['result'], 'seconds': round(time.time() - t, 1), 'usage': {a: u.get(a) for a in ('input_tokens', 'cache_creation_input_tokens', 'cache_read_input_tokens', 'output_tokens')}, 'models': list(o.get('modelUsage', {}))}
    with LOCK: open(KEEP, 'a').write(json.dumps(j, ensure_ascii=False) + '\n')
    return j
if __name__ == '__main__':
    P = json.load(open(f'{BIG}/claude_needles.json')); ks = sorted(P, key=lambda k: (int(k.split('|')[1]), int(k.split('|')[0]))); ks = ks[:int(sys.argv[2])] if '--limit' in sys.argv else ks
    with cf.ThreadPoolExecutor(2) as ex:
        for k, j in zip(ks, ex.map(lambda k: call(P[k], note=k), ks)): print(k, j['answer'][:60].replace('\n', ' '), j['usage'], j['seconds'], j['models'], flush=True)
