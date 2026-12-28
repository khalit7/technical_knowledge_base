"""Every C++ listing of the lesson, cut out of the built page, built and run as printed. The whole program runs as it is; the pieces take the place of the same lines in a copy of it.
usage, from src/ after build.sh: CARD_NAME=<name> python3 lesson6/check_listings.py <folder for the programs, outside the repository>"""
import html, os, re, subprocess, sys
D = os.path.abspath(sys.argv[1]); os.makedirs(D, exist_ok=True); page = open('../index.html').read(); t = page[page.index('id="t-read"'):page.index('id="t-adv"')]
P = [html.unescape(re.sub(r'<[^>]+>', '', p)) for p in re.findall(r'<pre class="mk-code">(.*?)</pre>', t, re.S)]; get = lambda a: next(p for p in P if a in p and '#include' not in p); whole = next(p for p in P if '#include' in p)
def run(name, src, *want):
    open(f'{D}/{name}.cu', 'w').write(src); subprocess.run(f'. ~/kb_data/cuda/env.sh; nvcc -arch=sm_120 {D}/{name}.cu -o {D}/{name}', shell=True, check=True, executable='/bin/bash')
    r = subprocess.run(f'. ~/kb_data/cuda/env.sh; card {D}/{name} 2>/dev/null', shell=True, check=True, executable='/bin/bash', capture_output=True, text=True).stdout; print(f'--- {name}\n{r}', end='')
    for w in want: assert re.search(w, r), (name, w)
def cut(s, a, b, new): i = s.index(a); j = s.index(b, i); return s[:i] + new + '\n' + s[j:]
n_ = 'n / 256'; big = lambda k: rf'{k}\D*1[34]\d\d(\.\d+)? us'
run('page_whole', whole, r'squared: 6\.25', big('launch and wait:'), big('card:'))
assert get('double middle') in whole and get('void nothing') == '__global__ void nothing() {}'
ev = get('cudaEventRecord'); run('page_events', cut(whole, '  double wrong[121]', '  float few[6]', ev + '\n  double wrong[121] = {}, waited[121] = {}, events[121] = {}; events[110] = ms * 1000; for (int k = 100; k < 121; k++) events[k] = ms * 1000;'), big('card:'))
sw = get('the queue is empty'); run('page_stopwatch', cut(whole, '    CHECK(cudaDeviceSynchronize());                       // the queue', '  }\n', sw.replace('double time', 'waited[k]') + '\n    wrong[k] = 0;'), big('launch and wait:'))
wk = get('void work'); m = whole.replace('// the time on', wk + '\n__global__ void nothing() {}\n// the time on', 1)
run('page_work', m.replace('square<<<n / 256, 256>>>(cx, cy, n);', 'work<<<n / 256, 256>>>(cx, cy, 1024, 0.99f, 0.01f);'), r'card:\D*5[0-9]\d\d us')
run('page_nothing', m.replace('square<<<n / 256, 256>>>(cx, cy, n);', 'nothing<<<n / 256, 256>>>();'), r'card:\D*4[78]\d us')
print('ok')
