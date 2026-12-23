"""Lesson 11: the faithfulness judge, Claude Sonnet (claude-sonnet-5-6) through `claude -p`, RAGAS-style: split the answer
into claims, check each claim against the passages only (supported, contradicted, or not in the passages), and say
which passages are relevant to the request. It never sees a label, a reference answer or the other items.

Items (written by items.py to $L11/judge_items.jsonl): wren's answers to SciFact claims, RAGTruth question-answering
responses (test split), the same RAGTruth responses with ten unrelated passages added (the length test), and wren's
k = 10 verdicts on the 31 abstentions lost from k = 3 (kind depth10, review round 3).
Cached in judge_cache.jsonl (this folder), keyed by the sha256 of (model, system prompt, user prompt); every attempt is
counted in calls.jsonl against the lesson's budget of 400; at most 2 at a time. Only public dataset text is sent.

  python3 judge.py plan | run [N] [kind]
"""
import hashlib, json, os, subprocess, sys, threading, time
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__))
L11 = os.path.expanduser(os.environ.get('L11', '~/kb_data/evaluation/l11'))
CWD = os.path.join(L11, 'judge_cwd')
CACHE = os.path.join(HERE, 'judge_cache.jsonl'); CALLS = os.path.join(HERE, 'calls.jsonl')
MODEL = 'claude-sonnet-5-6'; BUDGET = 400
lock = threading.Lock()
SYSTEM = 'You check whether an answer is supported by the passages it was written from. Reply only in the JSON format you are given.'
USER = """A system was given a request and some passages, and wrote an answer. Your job is to check the answer against the passages only: not against what you know about the world.

1. Split the answer into its claims: short statements, each checkable on its own. If the answer gives a verdict on the request (for example "Supported"), write the verdict out as one claim in full (for example "The passages support the claim that ..."). Leave out sentences that only repeat the request or say which passage the answer relies on.
2. For each claim, give "verdict": "supported" if the passages state or directly imply it, "contradicted" if the passages say otherwise, "not_in_passages" if they do neither. Give "passages": the numbers of the passages that support or contradict it (empty if none).
3. For each passage, in order, say whether it is relevant to the request: true if it holds information needed to answer the request, false otherwise ("relevant").

<request>
{request}
</request>

<passages>
{passages}
</passages>

<answer>
{answer}
</answer>"""
SCHEMA = {'type': 'object', 'properties': {
    'claims': {'type': 'array', 'items': {'type': 'object', 'properties': {
        'claim': {'type': 'string'}, 'verdict': {'type': 'string', 'enum': ['supported', 'contradicted', 'not_in_passages']},
        'passages': {'type': 'array', 'items': {'type': 'integer'}}}, 'required': ['claim', 'verdict', 'passages']}},
    'relevant': {'type': 'array', 'items': {'type': 'boolean'}}}, 'required': ['claims', 'relevant']}

def load(p):
    return [json.loads(l) for l in open(p)] if os.path.exists(p) else []
def used(): return len(load(CALLS))
def count_call(key, ok, note=''):
    with lock, open(CALLS, 'a') as f:
        f.write(json.dumps({'key': key, 'ok': ok, 'note': note[:200], 't': round(time.time())}) + '\n')
def prompt_of(it):
    ps = '\n\n'.join(f'passage {i+1}: {p}' for i, p in enumerate(it['passages']))
    return USER.format(request=it['request'], passages=ps, answer=it['answer'])
def key_of(it):
    return hashlib.sha256(json.dumps([MODEL, SYSTEM, prompt_of(it)]).encode()).hexdigest()[:24]

def call(it):
    os.makedirs(CWD, exist_ok=True); key = key_of(it)
    cmd = ['claude', '-p', '--model', MODEL, '--safe-mode', '--tools', '', '--strict-mcp-config', '--no-session-persistence',
           '--system-prompt', SYSTEM, '--output-format', 'json', '--json-schema', json.dumps(SCHEMA), prompt_of(it)]
    t0 = time.time()
    p = subprocess.run(cmd, cwd=CWD, capture_output=True, text=True, timeout=600)
    try:
        out = json.loads(p.stdout); v = out.get('structured_output') or json.loads(out['result'])
        assert isinstance(v['claims'], list) and isinstance(v['relevant'], list)
    except Exception as e:  # noqa: BLE001
        count_call(key, False, (p.stdout + p.stderr)[-200:])
        raise RuntimeError('bad reply: ' + (p.stdout + p.stderr)[-300:]) from e
    count_call(key, True)
    row = {'key': key, 'id': it['id'], 'kind': it['kind'], 'claims': v['claims'], 'relevant': v['relevant'],
           'seconds': round(time.time() - t0, 1), 'cost_usd': out.get('total_cost_usd'), 'models': list((out.get('modelUsage') or {}).keys())}
    with lock, open(CACHE, 'a') as f: f.write(json.dumps(row) + '\n')
    return row

def main():
    items = load(os.path.join(L11, 'judge_items.jsonl'))
    kind = sys.argv[3] if len(sys.argv) > 3 else None
    done = {r['key'] for r in load(CACHE)}
    todo = [it for it in items if key_of(it) not in done and (kind is None or it['kind'] == kind)]
    print(f'{len(done)} judged, {len(todo)} to judge, {used()} of {BUDGET} calls used', flush=True)
    if len(sys.argv) < 2 or sys.argv[1] != 'run': return
    n = int(sys.argv[2]) if len(sys.argv) > 2 else len(todo); todo = todo[:n]
    if used() + len(todo) > BUDGET: sys.exit('over the lesson\'s call budget')
    def one(it):
        if used() >= BUDGET: return
        try:
            r = call(it); print(it['id'], len(r['claims']), 'claims', r['seconds'], 's', r['cost_usd'], flush=True)
        except Exception as e:  # noqa: BLE001
            print('failed', it['id'], repr(e)[:300], flush=True)
            if 'limit' in repr(e).lower(): print('subscription limit reached: stopping', flush=True); os._exit(3)
    with ThreadPoolExecutor(2) as ex: list(ex.map(one, todo))

if __name__ == '__main__':
    main()
