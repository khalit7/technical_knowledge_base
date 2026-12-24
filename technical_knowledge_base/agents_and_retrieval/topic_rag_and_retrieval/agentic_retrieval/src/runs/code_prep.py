"""The code library and the 64 places asked for (PLAN.md, grep against an index). CPU. Pieces: cut before every def, class or decorator at the start of a line or one level in, at most 40 lines. Writes <BIG>/code_library.jsonl, code_targets.json, out/code_sets.json."""
import ast, random, re, collections
from library import *
ROOT = os.path.expanduser('~/kb_data/inference/venv/lib/python3.12/site-packages'); files = sorted(os.path.relpath(os.path.join(d, f), ROOT) for d, _, fs in os.walk(ROOT + '/vllm') for f in fs if f.endswith('.py')); files = [f for f in files if '/third_party/' not in f and '/__pycache__/' not in f]
pieces, defs, cand, lines_all, chars = [], collections.Counter(), [], 0, 0
for f in files:
    s = open(f'{ROOT}/{f}', encoding='utf-8').read(); L = s.split('\n'); lines_all += len(L); chars += len(s); cut = [i for i, l in enumerate(L) if re.match(r'( {4})?(async def |def |class |@)', l) and not (i and re.match(r'\s*@', L[i - 1]))]; at = sorted({0, *cut, len(L)}); cur = 0
    def put(a, b):
        for i in range(a, b, 40):
            t = '\n'.join(L[i:min(b, i + 40)]).rstrip()
            if t.strip(): pieces.append({'id': f'{f}:{i + 1}', 'title': f'{f}, line {i + 1}', 'text': t})
    for a, b in zip(at[1:], at[2:] + [None]):                 # fill a piece with whole definitions up to 40 lines
        if b is None or b - cur > 40: put(cur, a); cur = a
    try: tree = ast.parse(s)
    except SyntaxError: continue
    for n in ast.walk(tree):
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            defs[n.name] += 1; doc = ast.get_docstring(n)
            if doc and len(doc) >= 60 and not n.name.startswith('__') and len(n.name) > 5: cand.append({'name': n.name, 'file': f, 'line': n.lineno, 'kind': type(n).__name__, 'source': '\n'.join(L[n.lineno - 1:min(n.end_lineno, n.lineno + 59)])})
c = [x for x in cand if defs[x['name']] == 1]; random.Random(14).shuffle(c); seen, T = set(), []
for x in c:
    if x['file'] in seen: continue
    seen.add(x['file']); T.append(x)
    if len(T) == 64: break
open(f'{BIG}/code_library.jsonl', 'w').writelines(json.dumps(p, ensure_ascii=False) + '\n' for p in pieces); json.dump(T, open(f'{BIG}/code_targets.json', 'w'), indent=1)
json.dump({'files': len(files), 'lines': lines_all, 'characters': chars, 'pieces': len(pieces), 'names defined once, with a docstring': len(c), 'targets': len(T)}, open(HERE + '/out/code_sets.json', 'w'), indent=1); print(open(HERE + '/out/code_sets.json').read()); print([x['name'] for x in T][:20])
