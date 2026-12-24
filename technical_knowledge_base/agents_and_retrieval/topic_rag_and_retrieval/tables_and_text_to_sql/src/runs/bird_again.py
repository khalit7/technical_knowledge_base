"""Runs 4 (repair) and 5 (agreement), both on run 2's prompt 'both'."""
from common import *
from bird_told import prompts
B = bird(); P = prompts('both'); first = load('told')['both']
def repair(message):
    now = {x['id']: sql_of(first[str(x['id'])]['text']) for x in B}; talk = {x['id']: [{'role': 'user', 'content': p}, {'role': 'assistant', 'content': first[str(x['id'])]['text']}] for x, p in zip(B, P)}; hist = {x['id']: [] for x in B}
    for step in range(4):
        r = run_many([(x['db'], now[x['id']]) for x in B if step == 0 or hist[x['id']] and hist[x['id']][-1]['error']]); todo = [x for x in B if step == 0 or hist[x['id']] and hist[x['id']][-1]['error']]
        for x, (rows, e) in zip(todo, r): hist[x['id']].append({'sql': now[x['id']], 'error': e})
        bad = [x for x in todo if hist[x['id']][-1]['error']]; print(message, 'try', step, 'errors', len(bad), flush=True)
        if step == 3 or not bad: break
        for x in bad: talk[x['id']].append({'role': 'user', 'content': (f"The database answered: {hist[x['id']][-1]['error']}\nCorrect the query." if message else 'That query failed. Write it again.') + ' Return only the query, between ```sql and ```.'})
        a = ask_all([talk[x['id']] for x in bad])
        for x, y in zip(bad, a): talk[x['id']].append({'role': 'assistant', 'content': y['text']}); now[x['id']] = sql_of(y['text'])
    return hist
if __name__ == '__main__':
    save('repair', {'message': repair(True), 'blind': repair(False)})
    save('agree', [{x['id']: y['text'] for x, y in zip(B, ask_all(P, temperature=.7, seed=s))} for s in range(1, 6)])
