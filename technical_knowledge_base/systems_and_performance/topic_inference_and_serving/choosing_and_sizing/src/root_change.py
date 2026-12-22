"""The root step: take the old map and its three tools off the root, now that they live on this page.
Checks first, always: every old text must occur exactly once, every file to remove must exist, every link count must match.
  python3 root_change.py                      dry run: only checks, writes nothing (exit 1 on a problem)
  python3 root_change.py --apply --id <id>    applies, all or nothing; <id> is this page's Notion id (32 hex digits)
  --kb <folder>                               work on a copy of technical_knowledge_base/ instead
Lesson 12 was in its review fixes on 2026-12-22: what concerns it is reported as WAIT and never blocks the dry run.
Not done here, see root_change.md: pages.json, OWNERS.md, Notion, README texts, recomputing lesson 11, and rebuilding."""
import argparse, json, os, re, shutil, sys
here = os.path.dirname(os.path.abspath(__file__))
ap = argparse.ArgumentParser(); ap.add_argument('--apply', action='store_true'); ap.add_argument('--id', default=''); ap.add_argument('--kb', default=os.path.normpath(os.path.join(here, '../../../..')))
a = ap.parse_args()
if a.apply and not re.fullmatch(r'[0-9a-f]{32}', a.id): sys.exit('--apply needs --id with 32 hex digits')
NEW = a.id or 'NEW_PAGE_ID'
ROOTID = '3c65c17b0d0d81c08b3bc95ff45c7b13'
S = 'systems_and_performance/topic_inference_and_serving/'; R = S + 'src/'; P = R + 'parts/'; ME = 'choosing_and_sizing'
PAGE = '{{Serving: choosing and sizing, read last|n:@ID@}}'
L12 = S + 'llm_serving_in_production/'
E, CUT = [], []   # (group, file, old, new); (file, first words to cut, words that stay after the cut)
def e(g, f, old, new): E.append((g, f, old, new.replace('@ID@', NEW)))

# (a) the root's own sentences
H = P + '10_header.html'; M = P + '39_tab_more.html'
e('a', H, " Tabs: Advanced (the topic's old map, kept whole while the course is built), and three tools that move to later lessons and the read-last page (Serving simulator, Engine bench, Capacity planner).", ' The map of all the levers, the Capacity planner, the Serving simulator and the Engine bench are on the course\'s last page, ' + PAGE + '.')
e('a', H, 'plus 15 in closed asides; Advanced tab 39 min, plus 3.', 'plus 15 in closed asides.')
e('a', H, '<button role="tab" data-t="t-adv" aria-selected="false">Advanced</button><button role="tab" data-t="t-sim" aria-selected="false">Serving simulator</button><button role="tab" data-t="t-bench" aria-selected="false">Engine bench</button><button role="tab" data-t="t-plan" aria-selected="false">Capacity planner</button>', '')
e('a', P + '20_read_a.html', "The Advanced tab keeps the topic's old map whole while the course is built; the Serving simulator, Engine bench and Capacity planner tabs are tools that later lessons and the read-last page take over.", 'The course\'s tools (a capacity planner, a serving simulator, a bench of engines on a laptop) are on its last page, ' + PAGE + '.')
e('a', P + '20_read_h.html', '<li><b>Read last: Serving: choosing and sizing</b>: given a model, traffic and a latency promise, which engine, which tricks, how many GPUs, at what cost per million tokens? <i>Coming.</i></li>', '<li><b>Read last: {{Serving: choosing and sizing|n:@ID@}}</b>: given a model, traffic and a latency promise, which engine, which tricks, how many GPUs, at what cost per million tokens? With the Capacity planner, the Serving simulator and the Engine bench. <span class="rt">(@RT@)</span></li>'.replace('@RT@', re.match(r'Reading: (.*?)[.;]', open(os.path.join(here, 'reading_time.txt')).read())[1]))
e('a', M, 'The tabs of this page, the knowledge base pages it leans on', "The course's tools, the knowledge base pages this lesson leans on")
e('a', M, '<h3>This page</h3>', "<h3>This lesson, and the course's last page</h3>")
CUT.append((M, '<div class="sp"><div class="n">{{Advanced|#t-adv}}</div>', '<div class="sp"><div class="n">{{Serving simulator|'))
for t, n in (('sim', 'Serving simulator'), ('bench', 'Engine bench'), ('plan', 'Capacity planner')):
    e('a', M, '<div class="n">{{%s|#t-%s}}</div>' % (n, t), '<div class="n">{{%s|n:@ID@#t-%s}}</div>' % (n, t))
e('a', M, '(4) The techniques: sections 3 to 11 and the {{Serving simulator|#t-sim}}. (5) The engines: section 7, then ', '(4) The techniques: lessons 3 to 5, 8, 10 and 11, and the {{Serving simulator|n:@ID@#t-sim}}. (5) The engines: section 3 of ' + PAGE + ', then ')
e('a', M, 'linked from the corrections on the Advanced tab)', '{{read last|n:43b5c17b0d0d817395acef0a44b42f45}})')

# (b) the load generator moves with the bench. src/plan and src/sim STAY in the root as frozen code: the Advanced tabs of lessons 4, 7, 9 and 11
#     (and lesson 11's build) were computed with them, and this page's corrected copies give slightly different numbers (root_change.md, section 3)
D = S + 'distributed_and_disaggregated_serving/src/'
e('b', D + 'exp/vllm_tp.sh', 'LG=$H/../../../src/bench/scripts/loadgen.py', f'LG=$H/../../../{ME}/src/bench/scripts/loadgen.py')
e('b', S + 'vllm/src/knob/one.sh', 'LG=$H/../../../src/bench/scripts/loadgen.py', f'LG=$H/../../../{ME}/src/bench/scripts/loadgen.py')

for d in ('plan', 'sim'):
    f = R + d + '/README.md'; head = open(os.path.join(a.kb, f), encoding='utf-8').read().split('\n')[0]
    who = {'plan': 'lessons 9 (`src/gen_data.py`) and 11 (`src/recompute.py`, `src/code/mg_numbers.py`, `src/pd/pd_sim.py`)', 'sim': 'lessons 4 (`src/sched/`), 7 (`src/iso/traces.py`) and 11 (`src/pd/pd_sim.py`)'}[d]
    e('b', f, head + '\n', head + f'\n\n**Frozen, not the current version.** The current one, with its tab, is the closing page\'s: `choosing_and_sizing/src/{d}/`. This copy stays because {who} still use it; it counts the input table as read on every step, the current one does not. Do not edit it, and do not import it in new work.\n\n')

# (c) further-reading cards that send the reader to the root for the tools
e('c', S + 'batching_kv_cache_and_scheduling/src/parts/39_tab_more.html', 'The intuition for every mechanism here, the engines compared, and its Serving simulator, Engine bench and Capacity planner tabs.', 'Lesson 0: one request traced and timed. The engines compared, the Serving simulator, Engine bench and Capacity planner are on ' + PAGE + '.')
e('c', S + 'vllm/src/parts/39_tab_more.html', 'What every engine does, with its Serving simulator (checked against this scheduler), Engine bench and Capacity planner tabs.', 'Lesson 0: what every engine does. The Serving simulator (checked against this scheduler), Engine bench and Capacity planner are on ' + PAGE + '.')
e('c', S + 'distributed_and_disaggregated_serving/src/parts/39_tab_more.html', 'Its Capacity planner computes every planner number of the Advanced tab, and its Serving simulator is the engine behind the grid of A7.', 'The Capacity planner that computes every planner number of the Advanced tab, and the Serving simulator behind the grid of A7, are on ' + PAGE + '.')
e('c', L12 + 'src/parts/39_tab_more.html', 'The intuition for every mechanism, the engines compared; its Serving simulator, Engine bench and Capacity planner tabs are the evidence this page builds on; the Capacity planner is the tool behind A1.', 'Lesson 0: one request traced and timed. The engines compared, the Serving simulator, the Engine bench and the Capacity planner (the tool behind A1) are on ' + PAGE + '.')
e('c', S + 'prefill_decode_and_kv_cache/src/parts/30_tab_adv_a.html', "measured for the course's earlier root page in 2026-10; its Engine bench tab keeps every run", "measured for the course's earlier root page in 2026-10; the {{Engine bench|n:@ID@#t-bench}} keeps every run")
e('c', S + 'speculative_decoding/src/parts/23_js_sd_cost.js', '<a href="https://app.notion.com/p/' + ROOTID + '" target="_blank" rel="noopener noreferrer">Capacity planner</a>', '<a href="https://app.notion.com/p/@ID@#t-plan" target="_blank" rel="noopener noreferrer">Capacity planner</a>')

# (f) from the closing page's first review: one clause or sentence each in five lessons (two old facts brought back, two runs told apart, one range)
e('f', P + '20_read_a.html', 'a word or part of one, that a language model reads and writes)', 'a word or part of one, about three quarters of an English word on average by {{OpenAI\'s rule of thumb|https://help.openai.com/en/articles/4936856-what-are-tokens-and-how-to-count-them}}, that a language model reads and writes)')
e('f', S + 'prefill_decode_and_kv_cache/src/parts/20_read_f.html', '(calculated from its config.json, released 26 December 2024). A cache', '(calculated from its config.json, released 26 December 2024). That is about half of what Llama 3.1 8B keeps, a model 84 times smaller: 128 KiB per token (32 layers, 8 key-value heads of 128). A cache')
e('f', S + 'scheduling_and_latency/src/parts/20_read_e.html', '3 times that pace before users are let down.', '3 times that pace before users are let down. And 30 ms a token, 33 tokens a second, is about 6 times as fast as people read: adults read English at 238 words a minute on average ({{Brysbaert 2019|https://doi.org/10.1016/j.jml.2019.104047}}), about 5 tokens a second at three quarters of a word a token.')
e('f', S + 'vllm/src/parts/20_read_l.html', '(Triton @@w_tr_gain@@ more at 256 users)', '(Triton 9 to @@w_tr_gain@@ more at 256 users, in two comparisons)')
e('f', S + 'distributed_and_disaggregated_serving/src/parts/20_read_a.html', 'the middle one of 3 runs, which agree within about 1%.', 'the middle one of 3 runs, which agree within about 1%; lesson 3\'s 4,128 for one card is another run of the same setup.')

# (d) the root's browser check, without the tabs that left
C = R + 'check_stages.mjs'
e('d', C, "const STAGES = ['stg-hero'];", 'const STAGES = [];')
CUT += [(C, "['t-adv', 'rd-life-card'", "['t-read', 'l0-trip-card'"), (C, "// the Engine bench replay: [tab,", 'const SPLIT_TABS'), (C, "  // flows stop off screen\n", '  // step the stage to its last step'),
        (C, '  // the bench replay: plays on view', "  await tab(p, 't-more')"), (C, '  { const [t, card, ctl] = REPLAY;', '  await p.close();\n}\nawait b.close();')]
e('d', C, "[[null, 'sx-l0-trip']]],\n  ['t-plan', 'pln-ancard', 'pln-anctl', 'pln-anseg', [['fmt', 'pln-ansx'], ['kv', 'pln-ansx'], ['tp', 'pln-ansx']]]];", "[[null, 'sx-l0-trip']]]];")
e('d', C, "const SPLIT_TABS = ['t-read', 't-adv', 't-bench', 't-plan'];", "const SPLIT_TABS = ['t-read'];")
e('d', C, "  await tab(p, 't-adv'); if (width === 1400) await splits('t-adv');\n", '')
e('d', C, "  let cur = 't-adv';\n  for (const [t, card, ctl, seg, modes]", "  let cur = 't-read';\n  for (const [t, card, ctl, seg, modes]")
e('d', C, "  let cur = 't-adv';\n  for (const [t, card, ctl] of ANIMS)", "  let cur = 't-read';\n  for (const [t, card, ctl] of ANIMS)")
e('d', C, '  await p.click(`#tabs button[data-t="t-adv"]`); await wait(500);\n', '')

# files and folders that leave the root (their corrected copies are in this page's src/)
GONE = [P + x for x in sorted(os.listdir(os.path.join(a.kb, P))) if re.match(r'3[0-3]_', x) or x == '25_js_s3.js'] + [R + d for d in ('bench', 'read')]

# (links) every link or phrase elsewhere that calls a tool the root's: file -> how many
NAMES = {'capacity planner': 't-plan', 'serving simulator': 't-sim', 'engine bench': 't-bench'}
OWN = r"(?:(the|The) (?:parent|root|course's former|course's old|old root)(?: page)?(\\?'|&rsquo;)s )?"
LINK = re.compile(OWN + r'\{\{(?:(the) parent\'s )?(Capacity planner|Serving simulator|Engine bench)\|n:' + ROOTID + r'(?:#t-\w+)?\}\}( tab)?')
SAY = re.compile(r"\b(the|The) (?:parent|root)(?: page)?(\\?'|&rsquo;)s ((?:validated )?(?:Capacity planner|Serving simulator|Engine bench))")
def link(m): return (f"{m[1]} course{m[2]}s " if m[1] else '') + '{{' + ("the course's " if m[3] else '') + f'{m[4]}|n:{NEW}#{NAMES[m[4].lower()]}' + '}}' + (m[5] or '')
def say(m): return f'{m[1]} course{m[2]}s {m[3]}'
def reword(t):
    t, x = LINK.subn(link, t); t, y = SAY.subn(say, t)
    t, z = re.subn(r"\b(the|The) (?:parent|root)(?: page)?'s validated (\{\{Serving simulator\|n:)" + ROOTID, lambda m: f"{m[1]} course's validated {m[2]}{NEW}#t-sim", t); return t, x + y + z
COUNT = json.load(open(os.path.join(here, 'root_links.json'), encoding='utf-8')) if os.path.exists(os.path.join(here, 'root_links.json')) else {}

files, first, problems, n = {}, {}, [], 0
def get(f):
    if f not in files:
        try: files[f] = first[f] = open(os.path.join(a.kb, f), encoding='utf-8', newline='').read()
        except OSError: files[f] = first[f] = ''; problems.append(f'missing file {f}')
    return files[f]
W = lambda f: 'WAIT ' if f.startswith(L12) else ''
for g, f, old, nw in E:
    c = get(f).count(old)
    if c != 1: problems.append(f'{W(f)}({g}) {f}: found {c} times: {old[:90]!r}'); continue
    files[f] = files[f].replace(old, nw); n += 1
for f, x, y in CUT:
    t = get(f); i = t.find(x); j = t.find(y, i)
    if t.count(x) != 1 or j < 0: problems.append(f'(cut) {f}: {x[:60]!r}'); continue
    files[f] = t[:i] + t[j:]; n += 1
seen = {}
for d, _, fs in os.walk(os.path.join(a.kb, S)):
    if '/' + ME in d or not d.endswith('/src/parts') or d == os.path.join(a.kb, P).rstrip('/'): continue
    for x in sorted(fs):
        f = os.path.relpath(os.path.join(d, x), a.kb)
        if not x.endswith(('.html', '.js')) or os.path.getsize(os.path.join(a.kb, f)) > 3e6: continue
        t, c = reword(get(f))
        if c: seen[f] = c; files[f] = t
for f in sorted(set(seen) | set(COUNT)):
    if COUNT and seen.get(f, 0) != COUNT.get(f, 0): problems.append(f'{W(f)}(links) {f}: {seen.get(f, 0)} links and phrases, expected {COUNT.get(f, 0)}')
if not COUNT: json.dump(seen, open(os.path.join(here, 'root_links.json'), 'w'), indent=1)
for f in GONE:
    if not os.path.exists(os.path.join(a.kb, f)): problems.append(f'(remove) not there: {f}')
if os.path.exists(os.path.join(a.kb, R + 'bench')) and len(GONE) < 30: problems.append('(remove) fewer parts than expected')
# ledgers: the root's units that left get their new page and key; keys elsewhere that hold a changed phrase follow it
units = 0
plain = lambda s: re.sub(r"\b(the|The) (?:parent|root)(?: page)?'s ((?:validated )?)(capacity planner|serving simulator|engine bench)", r"\1 course's \2\3", s)
KEYS = json.load(open(os.path.join(here, 'root_keys.json'), encoding='utf-8'))   # page -> unit id -> new key, for the explicit edits
def ledger(page, change):
    global units
    f = page + 'src/ledger.json'; L = json.loads(get(f) or '[]'); byid = {str(u['id']): u for u in L}; before = units
    for u in L:
        k = plain(u['key'])
        if k != u['key'] and (page != S): u['key'] = k; units += 1
    for i, d in change.items():
        if i not in byid: problems.append(f'{W(page)}(ledger) {f}: no unit {i}'); continue
        byid[i].update(d); units += 1
    if units > before: files[f] = json.dumps(L, indent=1, ensure_ascii=False) + '\n'
moved = {}
for o in json.load(open(os.path.join(here, 'root_units.json'), encoding='utf-8')):
    if o['page'] == S[:-1]: moved[str(o['id'])] = {'key': o['key'], 'where': '', 'tab': 't-read'}
    else: moved[str(o['id'])] = {'label': 'owned:' + o['page'], 'key': o['key'], 'where': ''} if o['page'] else {'label': 'fat', 'note': 'left with the old map: ' + o['why']}
pages = {S} | {f.split('src/')[0] for f in seen} | {f.split('src/')[0] for _, f, _, _ in E} | {S + k for k in KEYS if k}
for page in sorted(pages):
    k = {i: (v if isinstance(v, dict) else {'key': v}) for i, v in KEYS.get(page[len(S):], {}).items()}
    ledger(page, {**(moved if page == S else {}), **k})
for f, t in files.items():
    if '\u2014' in t and '\u2014' not in first[f]: problems.append(f'em-dash in {f}')
for f in sorted(os.listdir(os.path.join(a.kb, P))):
    if f.endswith('.html') and P + f not in GONE:
        for w in re.findall(r'[Bb]eing rebuilt|>Coming|when rebuilt', get(P + f)): problems.append(f'WAIT {P + f} still says "{w}"')
hard = [p for p in problems if not p.startswith('WAIT')]
changed = [f for f, t in files.items() if t != first[f]]
print(f'{n} of {len(E) + len(CUT)} edits match once, {sum(seen.values())} links and phrases in {len(seen)} files, {len(GONE)} parts and folders to remove, {units} ledger units; {len(changed)} files changed; {len(hard)} problems, {len(problems) - len(hard)} waiting')
for p in problems: print(' -', p)
if not a.apply: sys.exit(1 if hard else 0)
if hard: sys.exit('nothing written')
for f in changed: open(os.path.join(a.kb, f), 'w', encoding='utf-8', newline='').write(files[f])
for f in GONE:
    p = os.path.join(a.kb, f); shutil.rmtree(p) if os.path.isdir(p) else os.remove(p)
print('applied; now rebuild:', *sorted({f.split('/src/')[0] for f in changed}), sep='\n  ')
