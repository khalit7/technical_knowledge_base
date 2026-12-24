"""The prompts for the language model, as files that generate.py answers. prompts.py lines | lines-windows | answers: writes ~/kb_data/rag/l11/<name>.prompts.jsonl ({'key', 'prompt', 'max'}), in an order in which prompts that start alike stand together."""
import sys
from chunks import *
LINE = '''<document>
{paper}
</document>
Here is the chunk we want to situate within the whole document
<chunk>
{piece}
</chunk>
Please give a short succinct context to situate this chunk within the overall document for the purposes of improving search retrieval of the chunk. Answer only with the succinct context and nothing else.'''   # Anthropic's published prompt, word for word
ASK = '''Answer the question about the scientific paper "{title}".
{ctx}Question: {question}
Give the shortest answer that is complete: a few words or one short sentence, in the paper's own words where possible. For a yes/no question, answer only "Yes" or "No".{unable}
Answer:'''
EXAMPLE = '1908.05828'
def main(what):
    P, Q, half, _ = load(); rows = []
    if what in ('lines', 'lines-windows'):
        for i, p in P.items():
            cs = {c for n in (('own-200',) + (('sentence',) if i == EXAMPLE else ()) if what == 'lines' else ('windows-200',)) for c in CUTS[n](p)}
            rows += [dict(key=f'{i}|{a}-{b}', prompt=LINE.format(paper=p.text, piece=p.text[a:b]), max=120) for a, b in sorted(cs)]
    if what == 'answers':
        rank = lambda n: json.load(open(f'{BIG}/rank/bge/{n}.json'))['rank']; R = {n: rank(n) for n in ('windows-200', 'own-200', 'own-200+line')}
        for q in Q:
            p = P[q['paper']]; ctx = {'nothing': None, 'whole paper': [(0, len(p.text))], 'marked paragraphs': q['paragraphs'][0], 'start': [(0, p.b[999] if p.n > 1000 else len(p.text))]}
            for n in R: ctx[n] = read(p, R[n][q['id']], 1000)[0]
            for n, c in ctx.items():
                t = '' if c is None else 'Use only the following passages from the paper.\n' + '\n\n'.join(f'passage {k}: {p.text[a:b].strip()}' for k, (a, b) in enumerate(c, 1)) + '\n\n'
                rows.append(dict(key=f"{n}|{q['id']}", prompt=ASK.format(title=p.title, ctx=t, question=q['question'], unable=''), max=100))
    with open(f'{BIG}/{what}.prompts.jsonl', 'w') as f: f.writelines(json.dumps(r, ensure_ascii=False) + '\n' for r in rows)
    print(what, len(rows), 'prompts')
if __name__ == '__main__': main(sys.argv[1])
