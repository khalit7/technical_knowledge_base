"""Runs the arms of PLAN.md against the server on port 8014 (gpu.sh starts it). The loop is loop.py's ask(), unchanged; this file only records what it sends and gets.
run.py <reader> <task> <arm> ...   reader: 7b or 4b (a name for the files); task: practice, count, claims, bill, code; writes <BIG>/gen/<reader>.<task>.<arm>.json"""
import re, string, collections, time, threading, copy
from concurrent.futures import ThreadPoolExecutor
READER, TASK, *ARMS = __import__('sys').argv[1:]; import os; os.environ['L14_LIBRARY'] = {'claims': 'scifact', 'code': 'code'}.get(TASK, 'hotpot')
from library import *; import loop
rec = threading.local(); lib = library(); real = loop.client
# ---- recording: every model call (tokens, seconds) and every search (query, passages, seconds)
class Rec:
    chat = property(lambda s: s); completions = property(lambda s: s)
    def create(self, **k):
        x = {'cache_salt': os.urandom(8).hex()} if getattr(rec, 'nocache', False) else {}
        if READER == '4b': x['chat_template_kwargs'] = {'enable_thinking': False}
        t = time.perf_counter(); r = real.chat.completions.create(**k, extra_body=x); rec.calls.append({'read': r.usage.prompt_tokens, 'written': r.usage.completion_tokens, 'seconds': time.perf_counter() - t, 'finish': r.choices[0].finish_reason}); return r
loop.client = Rec()
def recorded(find, show, name='search'):
    def f(query=None, pattern=None):
        q = query if query is not None else pattern
        if not isinstance(q, str) or not q.strip(): raise ValueError('an empty query')
        t = time.perf_counter(); ids = find(q); text = show(ids); rec.found.append({'tool': name, 'query': q, 'ids': ids if isinstance(ids, list) else [], 'seconds': time.perf_counter() - t}); return text
    return (lambda query: f(query=query)) if name == 'search' else (lambda pattern: f(pattern=pattern))
def one(prompt, max_tokens=400):
    r = loop.client.create(model='wren', messages=[{'role': 'user', 'content': prompt}], temperature=0, max_tokens=max_tokens); return [{'role': 'user', 'content': prompt}, {'role': 'assistant', 'content': r.choices[0].message.content or ''}]
# ---- judging
def norm(s): return re.sub(r'\b(a|an|the)\b', ' ', ''.join(c for c in s.lower() if c not in string.punctuation)).split()
def judge(p, g):
    a, b = norm(p or ''), norm(g); em = a == b; yn = {'yes', 'no', 'noanswer'}; c = sum((collections.Counter(a) & collections.Counter(b)).values()); f1 = 0. if not c else 2 * c / (len(a) + len(b)); s, l = sorted((a, b), key=len)
    if not em and (' '.join(a) in yn or ' '.join(b) in yn): f1, near = 0., False
    else: near = bool(s) and set(s) <= set(l) and len(l) <= 2 * len(s) + 1
    return {'right': bool(em or near), 'em': em, 'f1': f1}
def answer(m): x = re.findall(r'<answer>(.*?)</answer>', m[-1].get('content') or '', re.S) if m[-1]['role'] == 'assistant' else []; return x[-1].strip() if x else None
# a slip in the form ("-answer: X", "(answer: X)", "-answer> X </answer>") read as X; the same for every arm; PLAN.md, second change
def loose(m):
    p = answer(m)
    if p is not None or m[-1]['role'] != 'assistant': return p
    x = re.findall(r'answer\s*[:>]\s*(.+)', m[-1].get('content') or '', re.I); return re.sub(r'</?answer>?|[-)\s]+$', '', x[-1]).strip() if x else None
# ---- prompts
END = 'End your last message with the answer inside <answer> and </answer>: only a name, a date, a number, a short phrase, or yes or no.'
BASE = 'Answer the question. You can search a library of Wikipedia paragraphs, at most 5 times.'; HINT = ' One search is often not enough: a result may name the person or thing that you have to search for next.'; SAY = ' Before each search, say in one sentence what you still need to find out.'
LOOP = {'A': f'{BASE}\n{END}', 'B': f'{BASE}{HINT}\n{END}', 'C': f'{BASE}{HINT}{SAY}\n{END}'}; assert loop.RULES in LOOP.values()
ONE = {'P': f'Answer the question. Use these paragraphs, which a search in a library of Wikipedia paragraphs returned.\n{END}', 'Q': f'Answer the question. Use these paragraphs, which a search in a library of Wikipedia paragraphs returned. First say in one or two sentences what they tell you.\n{END}'}
C_END = 'End your last message with one word inside <answer> and </answer>: supported, contradicted, or unable (if the abstracts do not settle it).'
C_LOOP = f'Is this scientific claim supported or contradicted by scientific evidence? You can search a library of abstracts, at most 5 times. Base your answer strictly on the abstracts.\n{C_END}'; C_ONE = f'Is this scientific claim supported or contradicted by scientific evidence? Base your answer strictly on these abstracts, which a search in a library returned.\n{C_END}'
G_LOOP = 'Find the Python file in the source code of vLLM that the question is about. You can use the tools at most 5 times.\nEnd your last message with the path of the file inside <answer> and </answer>, as the tools print it.'
chosen = json.load(open(HERE + '/out/chosen.json')) if os.path.exists(HERE + '/out/chosen.json') else {}
SEARCH3 = copy.deepcopy(loop.TOOLS)
def tool(name, desc, par, pdesc): return {'type': 'function', 'function': {'name': name, 'description': desc, 'parameters': {'type': 'object', 'required': [par], 'properties': {par: {'type': 'string', 'description': pdesc}}}}}
GREP = tool('grep', 'Search the source code with a regular expression (case sensitive, line by line). Returns the first 20 matching lines with their files, and the number of matching lines.', 'pattern', 'a regular expression, such as def load_.*config')
CODE = tool('search', 'Search the source code by words and by meaning. Returns the 5 best matching pieces of code with their files.', 'query', 'what to look for, in a few words')
def grep(p):
    import subprocess; root = os.path.expanduser('~/kb_data/inference/venv/lib/python3.12/site-packages')
    r = subprocess.run(['rg', '-n', '--no-heading', '--sort', 'path', '-j', '4', '-g', '*.py', '-g', '!**/third_party/**', '-e', p, 'vllm/'], cwd=root, capture_output=True, text=True, timeout=60)
    if r.returncode > 1: raise ValueError(r.stderr.strip()[:300])
    L = r.stdout.split('\n')[:-1]; return '\n'.join(l[:200] for l in L[:20]) + f'\n({len(L)} matching lines{", the first 20 shown" if len(L) > 20 else ""})' if L else 'No matching line.'
# ---- one arm
def do(arm, qs, prior=None, workers=24):
    v = arm.split(':')[1] if ':' in arm else None; a = arm.split(':')[0]; k = int(re.sub(r'\D', '', a) or 0)
    if TASK == 'claims': rules, ones = (C_LOOP.replace(' Base your', f' One search is often not enough.{SAY} Base your') if v == 'C' else C_LOOP), C_ONE
    elif TASK == 'code': rules, ones = G_LOOP, None
    else: rules, ones = LOOP[v if v in LOOP else chosen.get(READER, {}).get('loop', 'A')], ONE[v if v in ONE else chosen.get(READER, {}).get('one', 'P')]
    loop.RULES = rules; loop.TOOLS = [GREP] if a == 'grep' else [GREP, CODE] if a == 'both' else [CODE] if a == 'search' else SEARCH3
    if TASK == 'claims' and a == 'loop': loop.TOOLS = [tool('search', 'Search a library of abstracts of scientific papers. Returns the 3 best matching abstracts.', 'query', 'what to look for, in a few words')]
    loop.FUNCTIONS = {'search': recorded(lambda q: lib.find(q, 5 if TASK == 'code' else 3), lib.show)}
    if TASK == 'code': loop.FUNCTIONS['grep'] = recorded(grep, lambda t: t, 'grep')
    label = 'Claim' if TASK == 'claims' else 'Question'
    def go(q):
        rec.calls, rec.found = [], []; rec.nocache = 'nocache' in arm; t = time.perf_counter()
        if a in ('loop', 'loop1', 'loop2', 'loop3', 'grep', 'search', 'both'): m = loop.ask(q['question'], limit=k if a[:4] == 'loop' and k else 5)
        else:
            n = 0 if a == 'memory' else k if a.startswith('one') else 3 * max(1, len(prior[q['id']]['found'])); s = ''
            if n: s = '\n\n' + recorded(lambda x: lib.find(x, n), lib.show)(q['question'])
            m = one((ones if n else f'Answer the question.\n{END}') + s + f'\n\n{label}: {q["question"]}')
        p = answer(m); r = {'id': q['id'], 'messages': m, 'answer': p, 'calls': rec.calls, 'found': rec.found, 'seconds': time.perf_counter() - t, 'raw_call': any('<tool_call' in (x.get('content') or '') for x in m if x['role'] == 'assistant')}
        if TASK in ('practice', 'count', 'bill'): r.update(judge(p, q['answer'])); ids = {i for f in rec.found for i in f['ids']}; r['both'] = set(q['gold']) <= ids; r['one_of_two'] = bool(set(q['gold']) & ids)
        if TASK == 'claims': r['verdict'] = {'supported': 'SUPPORT', 'contradicted': 'CONTRADICT', 'unable': 'NEI'}.get((p or '').lower().strip(' .'), 'OTHER')
        if TASK == 'code': r['right'] = (p or '').strip(' `.').split(':')[0].split(', line')[0] == q['file']
        return r
    with ThreadPoolExecutor(workers) as ex: return list(ex.map(go, qs))
if __name__ == '__main__':
    if TASK == 'claims': s = W.scifact(); qs = [{'id': i, 'question': s.claims[i]} for i in s.test]
    elif TASK == 'code': qs = json.load(open(BIG + '/code_questions.json'))
    else:
        Q = json.load(open(BIG + '/hotpot_questions.json')); qs = Q['practice' if TASK == 'practice' else 'count']
        if TASK == 'bill': qs = [q for t in ('bridge', 'comparison') for q in [x for x in qs if x['type'] == t][:20]]
    G = lambda a: f'{BIG}/gen/{READER}.{TASK}.{a.replace(":", "-")}.json'; os.makedirs(BIG + '/gen', exist_ok=True)
    for a in ARMS:
        t = time.time(); prior = {r['id']: r for r in json.load(open(G(a.replace('same', 'loop'))))} if a.startswith('same') else None; R = do(a, qs, prior, 1 if TASK == 'bill' else 24); json.dump(R, open(G(a), 'w'), ensure_ascii=False)
        n = len(R); print(READER, TASK, a, {'n': n, 'right': sum(bool(r.get('right')) for r in R), 'em': sum(bool(r.get('em')) for r in R), 'both': sum(bool(r.get('both')) for r in R), 'searches': round(sum(len(r['found']) for r in R) / n, 2), 'read': round(sum(c['read'] for r in R for c in r['calls']) / n), 'no answer': sum(r['answer'] is None for r in R), 'raw call': sum(r['raw_call'] for r in R), 'seconds': round(time.time() - t)}, flush=True)
