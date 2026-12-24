"""The 128 questions about the code, fixed before any search: by name (a template) and in other words (the frontier model, from the source; 4 calls). Checked: neither the name nor the file's name in it. Writes <BIG>/code_questions.json, out/code_questions.json."""
import json, os, re; from frontier import ask
BIG = os.path.expanduser('~/kb_data/rag/l14'); H = os.path.dirname(os.path.abspath(__file__)); T = json.load(open(BIG + '/code_targets.json')); out = []
P = """Below are {n} pieces of Python source code from one project. For each, write one question that a developer might ask who wants to find this code and knows what it does, but knows no name in it: not the function or class, not a variable, not the file. The question asks which file does this. Describe the behaviour specifically enough that only this code fits, in your own words, in one sentence of at most 35 words. Do not use any identifier from the code.
Answer with one line for each piece: its number, a tab, the question.

{s}"""
Q = {}
for i in range(0, 64, 16):
    part = T[i:i + 16]; r = ask(P.format(n=len(part), s='\n\n'.join(f'### {i + j + 1}\n{t["source"]}' for j, t in enumerate(part))))
    for l in r.strip().split('\n'):
        m = re.match(r'\s*(\d+)[.\t :)]+(.+)', l)
        if m: Q[int(m[1])] = m[2].strip()
assert sorted(Q) == list(range(1, 65)); bad = []
for n, t in enumerate(T, 1):
    stem = os.path.basename(t['file'])[:-3]; low = Q[n].lower()
    if t['name'].lower() in low or ('_' in stem and stem.lower() in low): bad.append((n, t['name'], Q[n]))
    out += [{'id': f'{n}n', 'kind': 'name', 'question': f'Which file defines `{t["name"]}`?', 'file': t['file'], 'name': t['name']}, {'id': f'{n}w', 'kind': 'words', 'question': Q[n], 'file': t['file'], 'name': t['name']}]
print('names in the question:', bad); json.dump(out, open(BIG + '/code_questions.json', 'w'), indent=1); json.dump(out, open(H + '/out/code_questions.json', 'w'), indent=0); [print(o['question'], '|', o['file'], o['name']) for o in out[1::12]]
