"""The program shown on the page sends wren the world's own prompts, letter for letter (no GPU: the model is replaced by a recorder).  python -B check_prompts.py"""
import os, sys
os.chdir(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, '../world')
import ragw as W, tiny
src = open('tiny_rag.py').read(); got = []
class Fake:
    def answer(self, ps, log=False): got.extend(ps); return [{'answer': ''}]
real = W.Wren; W.Wren = Fake; g = {'__file__': os.path.abspath('tiny_rag.py'), '__name__': 'x'}
exec(compile(src, 'tiny_rag.py', 'exec'), g); c = g['claim']; ids = [n for n, _ in g['bm25'].search(c, 3)]
want = [W.prompt(c), W.prompt(c, [(tiny.P[n]['title'].rstrip('.'), tiny.P[n]['text']) for n in ids], 3)]
print('the shown program sends the world\'s prompts:', got == want)
if got != want: print(repr(got), repr(want)); sys.exit(1)
