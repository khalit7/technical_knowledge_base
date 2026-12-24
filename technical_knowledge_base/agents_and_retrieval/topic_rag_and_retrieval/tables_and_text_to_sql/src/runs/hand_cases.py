"""Run 6: prints 40 of wren's disagreements with the corrected BIRD (drawn with seed 18) and all of Claude's, for reading by hand; the labels are in hand.json."""
import random
from common import *
B = {x['id']: x for x in bird()}; G = gold('new'); O = bird_old()
def show(i, name):
    x = B[i]; t = load('told')['both'][str(i)]['text'] if name == 'wren' else load('frontier')['bird'][str(i)]['text']; q = ' '.join(sql_of(t).split()); r, e = run_sql(x['db'], q)
    s = lambda r: None if r is None else f'{len(r)} rows {str(r[:3])[:260]}'
    print(f"\n=== {name} {i} [{x['db']}] {x['question']}\nNOTE {x['note']}\nREF  {' '.join(x['sql'].split())}\n  -> {s(G[i]['rows'])}\nOWN  {q}\n  -> {e or s(r)}  {'LOOSE' if r is not None and close(r, G[i]['rows']) else ''}")
if __name__ == '__main__':
    s = {int(k): v for k, v in json.load(open(BIG + '/both_scored.json')).items()}; w = sorted(random.Random(18).sample(sorted(i for i in s if not s[i]['ok']), 40)); f = load('frontier')['bird']; a = json.load(open(BIG + '/rows_frontier.json')); c = [int(i) for i in f if not same(clean(a[i][0]), G[int(i)]['rows'])]
    [show(i, 'wren') for i in w]; [show(i, 'claude') for i in c]
