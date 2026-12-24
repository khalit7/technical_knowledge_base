"""The frontier model (`claude -p`, no tools, no settings, an empty folder) on run 2's prompt 'both': 100 BIRD questions drawn with seed 18 and wren's 40. Every answer is kept by the hash of its prompt; at most 150 calls in all."""
import hashlib, random, subprocess
from common import *
from wren_questions import references
from wren_ask import NOTE
C = BIG + '/cache'; MODEL = 'opus'; _l = threading.Lock(); SYSTEM = 'You answer with exactly what is asked for, in the format that is asked for, and nothing else.'
def call(prompt):
    f = f"{C}/{hashlib.sha256((MODEL + SYSTEM + prompt).encode()).hexdigest()[:24]}.json"
    if os.path.exists(f): return json.load(open(f))
    with _l:
        log = f'{C}/calls.txt'; n = sum(1 for _ in open(log)) if os.path.exists(log) else 0
        if n >= 150: raise SystemExit('150 calls used')
        open(log, 'a').write(os.path.basename(f) + '\n')
    os.makedirs(C + '/empty', exist_ok=True); p = subprocess.run(['claude', '-p', '--model', MODEL, '--tools', '', '--system-prompt', SYSTEM, '--setting-sources', '', '--strict-mcp-config', '--no-session-persistence', '--output-format', 'json'], input=prompt, cwd=C + '/empty', capture_output=True, text=True, timeout=900)
    r = json.loads(p.stdout); r = r[-1] if isinstance(r, list) else r
    if r.get('is_error'): raise RuntimeError(str(r)[:400])
    x = {'text': r['result'], 'models': list(r.get('modelUsage') or {}), 'prompt': prompt}; json.dump(x, open(f, 'w'), ensure_ascii=False); return x
def pick(): return sorted(random.Random(18).sample([x['id'] for x in bird()], 100))
if __name__ == '__main__':
    B = {x['id']: x for x in bird()}; jobs = [('bird', i, sql_prompt(B[i]['question'], schema(B[i]['db'], values=True), B[i]['note'])) for i in pick()] + [('wren', x['id'], sql_prompt(x['question'], schema('wren', values=True), NOTE)) for x in references()]
    n = int(sys.argv[1]) if len(sys.argv) > 1 else len(jobs)
    with ThreadPoolExecutor(3) as ex: r = list(ex.map(lambda j: call(j[2]), jobs[:n]))
    out = {'bird': {}, 'wren': {}}
    for (s, i, _), x in zip(jobs, r): out[s][i] = {'text': x['text']}
    print({m for x in r for m in x['models']}, r[0]['text'][:300]); n == len(jobs) and save('frontier', out)
