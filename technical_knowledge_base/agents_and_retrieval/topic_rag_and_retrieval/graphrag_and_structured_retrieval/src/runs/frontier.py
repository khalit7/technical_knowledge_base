"""The frontier model: `claude -p`, no tools, no settings, an empty folder; every answer is kept by the hash of its prompt; at most 200 calls in all. After lesson 14's."""
import hashlib, json, os, subprocess, threading
B = os.path.expanduser('~/kb_data/rag/l17/cache'); MODEL = 'opus'; _l = threading.Lock()
SYSTEM = 'You answer with exactly what is asked for, in the format that is asked for, and nothing else.'
def ask(prompt, salt=''):
    f = f"{B}/{hashlib.sha256((MODEL + SYSTEM + prompt + salt).encode()).hexdigest()[:24]}.json"
    if os.path.exists(f): return json.load(open(f))['text']
    with _l:
        log = f'{B}/calls.txt'; n = sum(1 for _ in open(log)) if os.path.exists(log) else 0
        if n >= 200: raise SystemExit('200 calls used')
        open(log, 'a').write(os.path.basename(f) + '\n')
    os.makedirs(B + '/empty', exist_ok=True); p = subprocess.run(['claude', '-p', '--model', MODEL, '--tools', '', '--system-prompt', SYSTEM, '--setting-sources', '', '--strict-mcp-config', '--no-session-persistence', '--output-format', 'json'], input=prompt, cwd=B + '/empty', capture_output=True, text=True, timeout=900)
    r = json.loads(p.stdout); r = r[-1] if isinstance(r, list) else r
    if r.get('is_error'): raise RuntimeError(str(r)[:500])
    json.dump({'text': r['result'], 'models': r.get('modelUsage'), 'prompt': prompt}, open(f, 'w'), ensure_ascii=False); return r['result']
