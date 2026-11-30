"""The fingerprint toy (section 3b of the page): eight illustrative requests, a prompt built by a "Python" builder and by a
"Rust" builder carrying up to three port bugs, and the diff record the article describes (the first piece that differs,
the first differing byte, both lengths; no text), grouped by fingerprint.

  python3 src/recompute.py          writes src/inputs/fingerprints.json (the page's JS must reproduce every record)

What is real and what is illustrative:
  - The "Python" side is Python's own json.dumps with its defaults (ensure_ascii=True, separators ', ' and ': '), the
    behaviour the article names: it "escapes certain characters (e.g., an emoji) by replacing them with text codes".
  - The three bugs are the kinds the article reports (Figures 5, 8, 12): a tool description missing from the prompt,
    keys in another order at the same length, an emoji written as is. The requests, tools and texts are made up; the
    byte counts follow exactly from them.
  - The record format is the article's: step, piece, first differing byte, Python and Rust lengths in bytes.
    Grouping key here: the piece and the length gap (Python bytes minus Rust bytes). The article's fingerprint also
    uses the position in the prompt and a hash; one key is enough for these eight requests.
"""
import itertools, json, os

HERE = os.path.dirname(os.path.abspath(__file__))
SYSTEM = 'You are Claude, reached through the Messages API.'
WEB = {'name': 'web_search', 'description': 'Search the web and return the top results with their URLs.',
       'input_schema': {'type': 'object', 'properties': {'query': {'type': 'string'}}}}
ANSWER = {'name': 'final_answer', 'description': 'Give the final answer with the reasoning behind it.',
          'input_schema': {'type': 'object', 'properties': {'reasoning': {'type': 'string'}, 'answer': {'type': 'string'}}}}
WEATHER = {'name': 'get_weather', 'description': 'Current weather for a city.',
           'input_schema': {'type': 'object', 'properties': {'city': {'type': 'string'}, 'unit': {'type': 'string'}}}}
REQUESTS = [
    {'id': 1, 'tools': [WEB], 'text': 'What changed in the latest Rust release?'},
    {'id': 2, 'tools': [WEATHER], 'text': 'Weather in Oslo today?'},
    {'id': 3, 'tools': [ANSWER], 'text': 'Is 91 prime?'},
    {'id': 4, 'tools': [WEB, ANSWER], 'text': 'Find the newest crate for parsing JSON \U0001F980'},
    {'id': 5, 'tools': [], 'text': 'Thanks, that worked \U0001F389'},
    {'id': 6, 'tools': [ANSWER], 'text': 'Rate this crate \U0001F980 from 1 to 10'},
    {'id': 7, 'tools': [WEATHER], 'text': 'And tomorrow?'},
    {'id': 8, 'tools': [WEB], 'text': 'List this week’s rocket launches \U0001F680'},
]
BUGS = ['desc', 'order', 'emoji']  # missing web_search description; schema keys sorted; non-ASCII written as is


def pieces(req, bugs=()):
    tools = []
    for t in req['tools']:
        t = json.loads(json.dumps(t))
        if 'desc' in bugs and t['name'] == 'web_search':
            t['description'] = ''  # the Rust port did not yet call the service that supplies it
        if 'order' in bugs:
            t['input_schema']['properties'] = dict(sorted(t['input_schema']['properties'].items()))
        tools.append(t)
    msgs = [{'role': 'user', 'content': req['text']}]
    asc = 'emoji' not in bugs
    return [SYSTEM, json.dumps(tools, ensure_ascii=asc), json.dumps(msgs, ensure_ascii=asc)]


def record(req, bugs):
    py, rs = [p.encode('utf-8') for p in pieces(req)], [p.encode('utf-8') for p in pieces(req, bugs)]
    for k, (a, b) in enumerate(zip(py, rs)):
        if a != b:
            i = next((j for j in range(min(len(a), len(b))) if a[j] != b[j]), min(len(a), len(b)))
            return {'id': req['id'], 'step': 'build prompt', 'piece': k + 1, 'byte': i, 'py': len(a), 'rs': len(b)}
    return {'id': req['id'], 'match': True}


if __name__ == '__main__':
    out = {'requests': REQUESTS, 'system': SYSTEM, 'bugs': BUGS, 'cases': {}}
    for n in range(len(BUGS) + 1):
        for combo in itertools.combinations(BUGS, n):
            out['cases']['+'.join(combo) or 'none'] = [record(r, combo) for r in REQUESTS]
    json.dump(out, open(os.path.join(HERE, 'inputs', 'fingerprints.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    for k, v in out['cases'].items():
        d = [r for r in v if not r.get('match')]
        groups = {}
        for r in d:
            groups.setdefault((r['piece'], r['py'] - r['rs']), []).append(r['id'])
        print('%-16s differ %d  groups %s' % (k, len(d), {'piece %d, gap %+d' % g: ids for g, ids in groups.items()}))
