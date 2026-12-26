"""Collects numbers.json: by_hand.py, what the stages measured (out/s*.txt), the error text of each failure (out/f*.txt), the versions. Run after: KEEP=1 sh run.sh stages/..; python3 failures/run_all.py"""
import glob, json, os, re
import by_hand
H = os.path.dirname(os.path.realpath(__file__)); rd = lambda f: open(f'{H}/out/{f}.txt').read()
def one(f, pat, k=1): m = re.search(pat, rd(f)); assert m, (f, pat); return m[k] if isinstance(k, int) else [m[i] for i in k]
num = lambda s: float(s) if '.' in s else int(s)
M = {'lesson 0, first question, ms (median of 5 by the first piece)': {k: num(one('s00_whole_trip', re.escape(k) + r"\s+(?:ready|here) at\s+([\d.]+)")) for k in ('name', 'connection', 'key', "'The'", "'.'")},
     'lesson 0, second question, first piece, ms': num(rd('s00_whole_trip').split('again, on')[1].split('here at')[1].split()[0]),
     'lesson 2, answer after, ms': num(one('s02_tcp', r'answer after (\d+)')), 'lesson 2, with one packet lost, ms': num(one('s02_tcp_lost', r'answer after (\d+)')),
     'lesson 3, 5 MB': {k: dict(zip(('s', 'Mbit/s', 'trips'), map(num, one('s03_window', re.escape(k) + r'\s+([\d.]+) s\s+([\d.]+) Mbit/s\s+(\d+) trips', (1, 2, 3))))) for k in ('window of 64 KiB', 'window chosen by Linux')},
     'lesson 4, look-up, ms': {'nobody has it': num(one('s04_dns', r'Query time: (\d+)')), 'the resolver has it': num(re.findall(r'Query time: (\d+)', rd('s04_dns'))[1])},
     'lesson 9, answers after, ms': {k: json.loads(one('s09_twenty_questions', re.escape(k) + r'\s+\d connection\(s\)\s+answers after (\[.*?\])')) for k in ('HTTP/1.1', 'HTTP/2', 'HTTP/3')},
     'lesson 9, one packet lost, answers that came late, of 20': dict(zip(('HTTP/2', 'HTTP/3'), map(int, re.findall(r'late: (\d+) of 20', rd('s09_twenty_questions'))))),
     'lesson 10, the proxy gives up after, s': num(one('s10_proxy_hangs_up', r'status 504 after ([\d.]+)')), 'lesson 12, twelve questions, three copies': re.findall(r'(pick_first|round_robin)\s+(\{.*?\})', rd('s12_grpc')),
     'lesson 20, one login and one command': one('s20_ssh_jump', r'one login and one command: (.*)'), 'lesson 21': re.findall(r'(new login|one more channel)\s+(\d+) ms, the time of ([\d.]+) trips', rd('s21_ssh_tunnel'))}
E_ = {}
for f in sorted(glob.glob(H + '/out/f*.txt')):
    t = open(f).read(); L = [l.strip() for l in t.splitlines()]; name = os.path.basename(f)[:-4]
    E_[name] = {'what': re.search(r'== (lesson.*?) ==', t)[1], 'text': list(dict.fromkeys(l for l in L if re.match(r'curl: |httpx\.|HTTP/1.1 4|<title>|<head><title>|\{"error|TimeoutError|ssh: |.*Permission denied|.*HAS CHANGED|Host key verif|From .*Frag|.*open failed|8 s later:.*Error|proxy_buffering|try \d|data: \{"message', l)))}
V = {l.split(' ', 1)[0]: l.split(' ', 1)[1] for l in open(H + '/versions.txt').read().splitlines() if ' ' in l}; V.update({p: v for p, v in (l.split('==') for l in open(H + '/requirements.txt').read().split()) if p in ('mcp', 'a2a-sdk', 'aioquic', 'grpcio', 'websockets', 'httpx', 'h2', 'dnspython', 'cryptography', 'PyJWT', 'protobuf')})
json.dump({'about': "Canonical numbers of the protocols course's world. Written by build_numbers.py; quote from here. One run each unless it says median.", 'by_hand': by_hand.facts(), 'measured': M, 'failures': E_, 'versions': V}, open(H + '/numbers.json', 'w'), indent=1, ensure_ascii=False)
print(os.path.getsize(H + '/numbers.json'), 'bytes')
