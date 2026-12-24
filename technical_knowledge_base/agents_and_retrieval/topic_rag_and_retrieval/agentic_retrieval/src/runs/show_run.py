"""One saved run as the model saw it: the chat template of Qwen2.5 writes messages and tools as one text; each piece is given its writer (program, model, search) and its number of tokens. Writes out/run.json. Usage: show_run.py <arm file> <question id>"""
import json, os, sys, re; from transformers import AutoTokenizer
B = os.path.expanduser('~/kb_data/rag/l14'); H = os.path.dirname(os.path.abspath(__file__)); arm, qid = sys.argv[1:3]
tok = AutoTokenizer.from_pretrained(os.path.expanduser('~/.cache/huggingface/hub/models--Qwen--Qwen2.5-7B-Instruct/snapshots/a09a35458c702b33eeacc393d103063234e8bc28'), local_files_only=True); s = open(H + '/loop.py').read(); g = {}; exec(re.search(r'TOOLS = \[.*?\n(?=FUNCTIONS)', s, re.S)[0], g)
x = next(r for r in json.load(open(f'{B}/gen/{arm}.json')) if r['id'] == qid); M = x['messages']
for m in M:
    for c in m.get('tool_calls', []): c['function']['arguments'] = json.loads(c['function']['arguments']) if isinstance(c['function']['arguments'], str) else c['function']['arguments']
text = tok.apply_chat_template(M, tools=g['TOOLS'], tokenize=False); own = [None] * len(text); at = 0
def paint(piece, who):
    global at; i = text.index(piece, at); own[i:i + len(piece)] = [who] * len(piece); at = i + len(piece)
for m in M:
    if m['role'] == 'user': continue
    if m['role'] == 'tool': paint(m['content'], 'search')
    else:                                                                   # everything after "<|im_start|>assistant\n" up to and with <|im_end|> is the model's
        i = text.index('<|im_start|>assistant\n', at) + len('<|im_start|>assistant\n'); j = text.index('<|im_end|>', i) + len('<|im_end|>'); own[i:j] = ['model'] * (j - i); at = j
own = [o or 'program' for o in own]; e = tok(text, add_special_tokens=False, return_offsets_mapping=True); O = [own[a] for a, b in e['offset_mapping']]; parts = []
end = 0
for (a, b), w in zip(e['offset_mapping'], O):
    a, end = max(a, end), max(b, end)                                       # one character can be several tokens
    if parts and parts[-1]['who'] == w: parts[-1]['text'] += text[a:b]; parts[-1]['tokens'] += 1
    else: parts.append({'who': w, 'text': text[a:b], 'tokens': 1})
assert ''.join(p['text'] for p in parts) == text
out = {'arm': arm, 'question': qid, 'tokens': len(O), 'by': {w: O.count(w) for w in ('program', 'model', 'search')}, 'calls': x['calls'], 'parts': parts}; json.dump(out, open(H + '/out/run.json', 'w'), indent=1, ensure_ascii=False); print({k: out[k] for k in ('tokens', 'by', 'calls')}); print([(p['who'], p['tokens'], p['text'][:90]) for p in parts])
# demo.py on the messages of this same run, so that the page shows one run and not two (a second run may choose other words): out/demo.txt
import types, io, contextlib
for m in M:
    for c in m.get('tool_calls', []): c['function']['arguments'] = json.dumps(c['function']['arguments'], ensure_ascii=False)
sys.modules['loop'] = types.SimpleNamespace(ask=lambda q: M if q in M[0]['content'] else None); f = io.StringIO()
with contextlib.redirect_stdout(f): exec(open(H + '/demo.py').read(), {})
open(H + '/out/demo.txt', 'w').write(f.getvalue()); print(f.getvalue())
