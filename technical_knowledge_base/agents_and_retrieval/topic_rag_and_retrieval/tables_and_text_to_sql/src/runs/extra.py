"""Added on 2026-12-24 after the first results (PLAN.md, additions): longer answers for "all records", counting with the rows written out first, the repair of the story's query, and Claude with all records in the prompt."""
from common import *
import table_text as T
from wren_ask import NOTE, STORY, read_prompt
from wren_questions import references
def server():
    S = json.load(open(OUT + '/wren_search.json')); Q = references(); out = {}
    out['all_long'] = ask_all([read_prompt(x['question'], S['records'], 'These are all records of our collection') for x in Q], max_tokens=5000, workers=8)
    p = sql_prompt(STORY, schema('wren', values=True), NOTE); a = ask(p); m = [{'role': 'user', 'content': p}, {'role': 'assistant', 'content': a['text']}]; e = run_sql('wren', sql_of(a['text']))[1]; talk = [a['text'], e]
    if e: b = ask(m + [{'role': 'user', 'content': f'The database answered: {e}\nCorrect the query. Return only the query, between ```sql and ```.'}]); talk += [b['text'], run_sql('wren', sql_of(b['text']))]
    out['story_repair'] = talk; q = sql_of(ask(sql_prompt(STORY, schema('wren', values=True)))['text']); r = run_sql('wren', q)[0]
    out['story'] = [q, r, ask(f'Question: {STORY}\n\nThis query was run on our database:\n{q}\n\nResult:\n{r}\n\nAnswer the question in one sentence.')['text']]; print(out['story'], out['story_repair'])
    save('extra_wren', out); C = T.cases(); ans = {}
    for name, f in (('markdown', T.md), ('html', T.html)):
        r = ask_all([f"{f(c['rows'])}\n\n{c['count'][0]} First write out every row that counts, one on each line, numbered. End with one line that has only \"Answer: \" and the value." for c in C], max_tokens=6000); ans[f'{name} count, rows first'] = dict(enumerate(r)); print(name, np.mean([y['written'] for y in r]), flush=True)
    save('extra_table', ans)
def claude():
    from frontier import call
    S = json.load(open(OUT + '/wren_search.json')); Q = references(); out = {}
    for i in (0, 1, 7, 19, 25): x = call(read_prompt(Q[i]['question'], S['records'], 'These are all records of our collection')); out[i] = [Q[i]['question'], Q[i]['answer'], x['text'][-400:]]; print(out[i], flush=True)
    save('extra_claude', out)
if __name__ == '__main__': {'server': server, 'claude': claude}[sys.argv[1]]()
