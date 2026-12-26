"""Recomputes the numbers of the lesson's text from the recorded runs and from the two sums that it does by hand. usage: python3 lesson22/check_numbers.py"""
import html, json, os, re, runpy, sys
H = os.path.dirname(os.path.realpath(__file__)); J = lambda n: json.load(open(f'{H}/out/{n}.json')); sys.argv = ['fill']; T = runpy.run_path(H + '/fill.py')['TIMES']
t = re.sub(r'<script.*?</script>|<style.*?</style>', ' ', open(H + '/../../index.html').read(), flags=re.S); t = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', t))); bad = 0; n = 0
def has(s, why=True):
    global bad, n; n += 1
    if not why or s not in t: bad += 1; print('PROBLEM', s, bool(why))
new, op, slow = T['new'], T['open'], T['slow']; tok = json.loads(J('permission')['token']['out']); now = int(J('permission')['now']['out']); sec = {k: J(k)['program']['s'] for k in ('connection', 'permission', 'name', 'key', 'request')}
for x in new: has(str(x))
has('0 0 0 80', op == [0, 0, 0, 80]); has('2,725 − 243 = 2,482', slow[3] - slow[2] == 2482); has('2,402 in the service', 2482 - 80 == 2402); has('Only 284', round((new[2] + new[3]) / 2) == 284)
has(f"{tok['exp']} − {tok['iat']} = 600", tok['exp'] - tok['iat'] == 600); has(f"{now} − {tok['exp']} = 63 seconds", now - tok['exp'] == 63)
for k, s in (('connection', '5.2 s'), ('permission', '0.4 s'), ('name', '0.2 s'), ('key', '0.3 s'), ('request', '60.5 s')): has(s, f'{sec[k]:.1f} s' == s)
has('50 seconds more', '\t50\t' in J('name')['ttl']['out']); has('725 ms here', J('healthy')['whole']['out'].endswith('took 0.724782 s\n')); has('The answer was there after 0.32 s', 'took 0.32' in J('permission')['whole']['out']); has('after 0.24 s: three trips', 'took 0.24' in J('key')['whole']['out']); has('after 161 ms', 'after 161 ms' in J('name')['whole']['err'])
has('65,536 bytes / 0.08 s = 819,200', round(65536 / .08) == 819200); has('100 × 4 × 80 = 32,000', 100 * 4 * 80 == 32000); has('103 × 80 = 8,240', 103 * 80 == 8240)
has('140 + 80 + 80 = 300 ms'); has('at 30.3 s', .3 + 30 == 30.3); has('0.34 + 60 + 0.04 = 60.38 s', round(.34 + 60 + .04, 2) == 60.38); has('0.34 + 40 + 0.04 = 40.38 s', round(.34 + 40 + .04, 2) == 40.38); has('at 69.38 s', round(40.38 + 29, 2) == 69.38); has('40 + 29 = 69 s')
print(n, 'numbers,', bad, 'problems'); sys.exit(bool(bad))
