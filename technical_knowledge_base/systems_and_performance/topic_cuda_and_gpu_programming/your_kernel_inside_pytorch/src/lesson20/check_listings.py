"""Cuts the listings out of the built page and runs them as printed, in a fresh folder, and the variants that the text tells in words. run.sh listings keeps the lines in out/listings.txt.
usage: python3 check_listings.py <empty folder> <wrapper of the card's lock>; gpt.py, page.py and alice.txt are copied into the folder by run.sh"""
import html, os, re, subprocess as sp, sys
H = os.path.dirname(os.path.realpath(__file__)); B, card = sys.argv[1:]; page = open(H + '/../../index.html').read(); bad = 0
pre = [html.unescape(x) for x in re.findall(r'<pre class="yk-code[^"]*">([\s\S]*?)</pre>', page)]; own = lambda n: open(f'{H}/{n}').read().rstrip()
def say(ok, *t):
    global bad; bad += not ok; print('ok   ' if ok else 'WRONG', *t, flush=True)
NAMES = ['first.cu', 'build.py', 'mine.cu', 'mine.py', 'sometimes.py', 'pieces.py', 'by_type.py', 'square_back.py', 'nudge32.py', 'forgot.py', 'one_row.py', 'way_back.py', 'small.py', 'train.py', 'write.py', 'compiled.py', 'shop.cu', 'shop.py']
for n in NAMES:
    c = next((q for q in pre if q.split('# WRONG on purpose, too\n')[-1] == own(n)), None); say(c, 'printed whole:', n)
    if c: open(f'{B}/{n}', 'w').write(c + '\n')
def go(name, args, want):
    r = sp.run([*card.split(), 'python', *args], cwd=B, capture_output=True, text=True); o = '\n'.join(l for l in r.stdout.strip().split('\n') if not re.match('acquired|released', l)); say(re.search(want, o), name, '|', (o or r.stderr[-200:]).replace('\n', '; ')[:260])
def race():                              # the wrong program has clean starts, too (one here): up to 4 starts, each printed
    seen = []
    for _ in range(4):
        r = sp.run([*card.split(), 'python', 'sometimes.py', 'first'], cwd=B, capture_output=True, text=True).stdout; seen.append(re.findall(r'wrong in (\d+) of 200', r))
        if len(seen[-1]) == 2 and seen[-1][1] != '0': break
    say(len(seen[-1]) == 2 and seen[-1][1] != '0' and all(x[0] == '0' for x in seen if x), 'sometimes.py first | wrong rounds (usual stream, own stream) in each start:', seen)
mode = os.environ.get('PART', 'all')
if mode in ('all', '1'):
    go('one_row.py (builds mine.cu)', ['one_row.py'], r'0\.1875, -0\.7, 0\.45, 0\.0625'); race(); go('sometimes.py mine', ['sometimes.py', 'mine'], r'in 0 of 200[\s\S]*in 0 of 200')
    go('pieces.py', ['pieces.py'], r'invalid argument'); go('by_type.py', ['by_type.py'], r"for 'Long'"); go('nudge32.py', ['nudge32.py'], r'True\n.*False'); go('square_back.py', ['square_back.py'], r'\[12\.\]'); go('forgot.py', ['forgot.py'], r'scores.grad None'); go('way_back.py', ['way_back.py'], r'ours +\d\.\de-08')
if mode in ('all', '2'):
    go('train.py', ['train.py'], r'300 +(\S+) +\1'); go('write.py', ['write.py'], r"'(.*)'\nours +'\1'"); go('compiled.py', ['compiled.py'], r'model: 1 '); go('shop.py', ['shop.py'], r'^True')
    s = own('mine.cu'); a = '  at::Tensor x = given.contiguous();     // one after the other, no gaps\n'; assert s.count(a) == 1; open(f'{B}/mine.cu', 'w').write(s.replace(a, '  const at::Tensor& x = given;\n')); open(f'{B}/v.py', 'w').write("import torch, mine\nprint(mine.square(torch.arange(12., device='cuda').view(3, 4)[:, ::2]).tolist())\n")
    go('Your turn 3: without contiguous()', ['v.py'], r'\[\[0\.0, 1\.0\], \[4\.0, 9\.0\], \[16\.0, 25\.0\]\]')
for q in pre:
    if q.startswith(('template', '// the way back', '// one thread block of 64', 'at::Tensor square_card(const at::Tensor& given')): say(q in own('mine.cu'), 'shown alone, as in mine.cu:', q.split('(')[0].replace('\n', ' ')[-40:])
q = next(q for q in pre if q.startswith('def keep_shares')); say(all(x in own('mine.py') for x in q.split('\n\n\n')), 'the rule shown in section 6 is the one in mine.py')
q = next(q for q in pre if q.startswith('def with_pytorch')); say(all(x in own('small.py') for x in q.split('\n\n\n')), 'the two ways of mixing are those of small.py')
flat = lambda t: [re.sub(r'\s+', ' ', re.sub(r'\s*//.*', '', l)).strip() for l in t.split('\n') if l.strip()]; whole = set(flat(own('mine.cu')) + flat(own('mine.py')) + flat(own('first.cu')))
for q in pre:
    if q.startswith(('m.def', 'joined<<<', 'joined_back<<<', 'load_mine("mine"', 'TORCH_LIBRARY(first')): say(all(l in whole for l in flat(q)), 'these lines stand in the files:', q[:40].replace('\n', ' '))
print('problems', bad); sys.exit(bool(bad))
