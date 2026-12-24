"""Run 2 (what the model must be told) and its uncorrected twin. Writes out/told.json: for each arm and question the answer, the query, right by both rules, the error, tokens."""
from common import *
B = bird(); O = bird_old()
ARMS = {'none': lambda x: ('', ''), 'schema': lambda x: (schema(x['db']), ''), 'values': lambda x: (schema(x['db'], values=True), ''), 'note': lambda x: (schema(x['db']), x['note']),
        'both': lambda x: (schema(x['db'], values=True), x['note']), 'described': lambda x: (schema(x['db'], values=True, describe=True), x['note'])}
def prompts(arm): return [sql_prompt(x['question'], *ARMS[arm](x)) for x in B]
if __name__ == '__main__':
    out = {}
    for a in ARMS:
        t = time.time(); r = ask_all(prompts(a)); out[a] = {x['id']: y for x, y in zip(B, r)}; print(a, round(time.time() - t), 's; read', np.mean([y['read'] for y in r]).round(), 'cut', sum(y['finish'] != 'stop' for y in r), flush=True)
    r = ask_all([sql_prompt(O[x['id']]['question'], schema(x['db'], values=True), O[x['id']]['note']) for x in B]); out['both_old'] = {x['id']: y for x, y in zip(B, r)}
    save('told', out)
