"""Lesson 0's checks: the code and output on the page are the scripts' and still what they print; every number of the Reading tab is in l0.json (or derived here); the tables match;
the move kept every address: each id of the page before the course (ids.txt, written from it on 2026-12-23) is still on the page, in Advanced or its own tab (the atlas's own ids, da-*, are on lesson 18's page since the same day).
usage: python3 lesson0/check_lesson.py   (from src/, after build.sh; standard library only)"""
import html, json, re, subprocess, sys, tempfile
from pathlib import Path
here = Path(__file__).resolve().parent; src = here.parent; bad = 0
page = (src.parent / 'index.html').read_text(); t = page[page.index('<div class="tab" id="t-read"'):page.index('<div class="tab" id="t-adv"')]
def no(*a):
    global bad
    print(*a); bad += 1
plain = lambda s: re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', s))).strip()
for pid, f in (('l0-json', 'one_message.json'), ('l0-add', 'add_message_shown.py'), ('l0-show', 'show_chat.py'), ('l0-lite', 'first_database.py'), ('l0-liteo', 'first_database.out'), ('l0-pg', 'from_code.py'), ('l0-pgo', 'from_code.out')):
    if html.unescape(re.search(rf'<pre[^>]*id="{pid}">(.*?)</pre>', t, re.S).group(1)).strip() != (here / f).read_text().strip(): no('page differs from', f)
squeeze = lambda s: re.sub(r'\s+', ' ', s)
ran = squeeze(re.sub(r' *#.*', '', (src / 'world/chats_file/add_message.py').read_text()))
if squeeze(re.sub(r' *#.*', '', (here / 'add_message_shown.py').read_text())).split('def ')[1].strip() not in ran: no('add_message_shown.py is not the program that ran')
ren = squeeze(html.unescape(re.search(r'id="l0-ren">(.*?)</pre>', t, re.S).group(1)))
if ren not in squeeze((here / 'add_by_rename.py').read_text()): no('the rename lines are not the ones that ran')
with tempfile.TemporaryDirectory() as d:
    for want in ('first_database.out', None):
        out = subprocess.run([sys.executable, here / 'first_database.py'], cwd=d, capture_output=True, text=True).stdout
        if want and out != (here / want).read_text() or not want and len(out.splitlines()) != 4: no('first_database.py prints something else now')
LOST = json.loads((src / 'world/numbers.json').read_text())['sessions']['lost update, READ COMMITTED']['steps']
L = json.loads((here / 'l0.json').read_text()); F, S, B = L['file'], L['small'], L['big']; n = lambda x: f'{x:,}'
rows = [[plain(c) for c in re.findall(r'<t[dh][^>]*>(.*?)</t[dh]>', r, re.S)] for r in re.findall(r'<tr[^>]*>(.*?)</tr>', t, re.S)]
want = [[n(g['messages']), n(s['bytes read']), n(g['bytes written']), n(g['bytes that are new'])] for g, s in zip(F['grow'], F['show'])]
want += [['without an index', n(B['without']['pages']), n(B['without']['pages'] * 8192)], ['with an index on chat_id', n(B['with']['pages']), n(B['with']['pages'] * 8192)]]
for r in want:
    if r not in rows: no('table row not on the page', r)
text = plain(re.sub(r'<style.*?</style>', ' ', t, flags=re.S)); k = F['kill']; two = F['two']
facts = {f"{n(k[1]['bytes after the kill'])} bytes have arrived": 1, f"{n(k[1]['complete messages left'])} complete messages": 1, f"left {k[0]['complete messages left']} of 8 messages": 1, f"{n(F['rename']['bytes written'])} bytes for {F['grow'][1]['bytes that are new']} new ones": F['rename']['killed: messages in chats.json'] == 10000,
    'the ninth is Karim\'s': two['messages at the end'] == 9 and two['the last one']['user_name'] == 'Karim' and not two["Emma's message is there"] and two['exit codes of the two writers'] == [0, 0], 'then read 9 messages and wrote 10': F['lock']['messages at the end'] == 10 and F['lock']['the second writer waited before reading'],
    'There are 9 messages : the old eight and Emma\'s': all(r['messages after the restart'] == 9 and r['the last one'][1] == 1 for r in S['kill']), 'database system was not properly shut down; automatic recovery in progress': all('not properly shut down; automatic' in r['log'][0] for r in S['kill']),
    'Now there are 10': S['two'][-1]['rows'] == [[10]], 'And nobody had to wait': not any('waits for' in s for s in S['two']), 'duplicate key value violates unique constraint': S['both choose 9'][3]['code'] == '23505', S['no such chat']['error']: 1,
    f"3 of the index, to find out where the messages are, and the {len(B['table pages with its messages'])} pages": B['with']['pages'] == 3 + len(B['table pages with its messages']), f"{n(B['index']['pages'])} pages here": 1, 'one chat of 24 messages': B['with']['rows'] == B['without']['rows'] == 24, 'about 2.5 seconds': abs(F['grow'][2]['seconds (rough, median)'] - 2.5) < .5,
    'one click on one chat reads 157.5 MB': round(F['show'][2]['bytes read'] / 1e6, 1) == 157.5,
    'and 10 are left': S['the database subtracts'][-1]['rows'] == [[10]] and 'waits for' in S['the database subtracts'][3],
    '60 are left, not 10': [s['rows'][0][0] for s in LOST if 'rows' in s] == [90, 90, 60] and 'waits for' in LOST[5], 'so 90 − 50 − 30 = 10': 90 - 50 - 30 == 10}
for f, true in facts.items():
    if f not in text: no('not on the page:', f)
    if not true: no('not what was measured:', f)
known = {c for r in want for c in r} | {n(k[1]['bytes after the kill']), n(k[1]['complete messages left']), n(B['index']['pages']), '10,001', '10,000', '1,000,000', '8,192', '8,000'}   # 8,000: Python passes a text file on in pieces of io.DEFAULT_BUFFER_SIZE = 8,192; measured on 2026-12-23: 8,190 to 8,192 bytes
sql = lambda pid: squeeze(html.unescape(re.search(rf'<pre[^>]*id="{pid}">(.*?)</pre>', t, re.S).group(1))).rstrip(';')
if sql('l0-begin').split('; ') != ['BEGIN', S['two'][4]['sql'].replace(' RETURNING id', ''), 'COMMIT']: no('l0-begin is not what ran')
if sql('l0-minus') != S['the database subtracts'][3]['sql']: no('l0-minus is not what ran')
odd = sorted(set(re.findall(r'(?<![\w.,])\d{1,3}(?:,\d{3})+', text)) - known); [no('unknown number', x) for x in odd if x != '500,025']
ids = set(re.findall(r'\sid="([^"]+)"', page)); gone = [i for i in (here / 'ids.txt').read_text().split() if i not in ids and i != 'rd-nav' and not i.startswith('da-')]; [no('address lost: #' + i) for i in gone]
adv = page[page.index('<div class="tab" id="t-adv"'):page.index('<div class="tab" id="t-sql"')] if '<div class="tab" id="t-sql"' in page else page
for i in re.findall(r'^(?:rd|g)-\S+$', (here / 'ids.txt').read_text(), re.M):
    if i != 'rd-nav' and f'id="{i}"' not in adv: no('not in Advanced: #' + i)
if chr(8212) in t: no('em-dash')
print('problems', bad); sys.exit(1 if bad else 0)
