"""Lesson 0: the three ways chats.json breaks, each made to happen. python three_failures.py [grow|kill|two]   -> ../runs/file_*.json (temporary files outside the repository)
grow: what one new message costs at 8, 10,000 and 1,000,000 messages, in bytes counted by the kernel for the process (/proc/self/io), not in time.
kill: add_message.py unchanged is killed (SIGKILL) while it writes. Reproducible without luck: the writer reports each write to the file and stops there until the killer answers.
two:  two processes run add_message.py unchanged in the order read, read, write, write (forced, not hoped for)."""
import json, os, signal, statistics, subprocess, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, HERE + '/..']
from add_message import add_message
TMP = os.path.expanduser('~/kb_data/db/world/tmp_file'); os.makedirs(TMP, exist_ok=True); RUNS = HERE + '/../runs'; os.makedirs(RUNS, exist_ok=True)
EIGHT = json.load(open(HERE + '/chats.json'))


def io(): return {k: int(v) for k, v in (l.split(': ') for l in open('/proc/self/io').read().split('\n') if l)}


def file_of(n, path):
    """n messages: the eight, then the eight's texts again and again with new ids."""
    json.dump([dict(EIGHT[i % 8], id=i + 1) for i in range(n)], open(path, 'w'), indent=1); return os.path.getsize(path)


def grow():
    out = []
    for n in (8, 10_000, 1_000_000):
        p = TMP + '/grow.json'; size = file_of(n, p); times = []
        for k in range(5 if n > 8 else 20):
            z = io(); a = io(); own = a['rchar'] - z['rchar']; t = time.perf_counter(); add_message(p, 'Karim', 'Money back', 'user', 'Thank you!'); times.append(time.perf_counter() - t); b = io()
            if not k: read, wrote = b['rchar'] - a['rchar'] - own, b['wchar'] - a['wchar']; after = os.path.getsize(p); assert wrote == after and read == size, (read, wrote, size, after)
        out.append({'messages': n, 'file bytes before': size, 'bytes read': read, 'bytes written': wrote, 'bytes that are new': after - size, 'seconds (rough, median)': float(f'{statistics.median(times):.2g}')})
    os.remove(TMP + '/grow.json'); return out


# The child runs add_message unchanged; only open() is wrapped, so that it reports the file's size after opening it for writing and after every write that
# reached the file (Python hands its text over in pieces of 8 KB), and then waits for the parent, which decides when to kill.
CHILD = '''
import builtins, os, sys
sys.path.insert(0, sys.argv[1]); real = open
def watched(path, mode='r', *a, **k):
    f = real(path, mode, *a, **k)
    if mode == 'w':
        last, write = [-1], f.write
        def report():
            size = os.fstat(f.fileno()).st_size
            if size != last[0]: last[0] = size; os.write(1, b'%d\\n' % size); sys.stdin.readline()
        def slow(s): n = write(s); report(); return n
        f.write = slow; report()
    return f
builtins.open = watched
from add_message import add_message
add_message(sys.argv[2], 'Karim', 'Money back', 'user', 'Thank you!')
'''


def kill():
    out = []
    for n, share in ((8, 0), (10_000, .5)):                        # eight messages fit into one piece: the file is empty from opening to closing. 10,000: at half
        p = TMP + '/kill.json'; before = file_of(n, p); c = subprocess.Popen([sys.executable, '-c', CHILD, HERE, p], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)
        while int(c.stdout.readline()) < share * before: c.stdin.write('\n'); c.stdin.flush()
        os.kill(c.pid, signal.SIGKILL); c.wait(); text = open(p).read()
        try: json.loads(text); error = None
        except json.JSONDecodeError as e: error = f'{type(e).__name__}: {e}'
        out.append({'messages before': n, 'bytes before': before, 'bytes after the kill': len(text), 'complete messages left': text.count('}'), 'exit': c.returncode, 'the last characters': text[-60:], 'reading it again': error})
    os.remove(p); return out


def two():
    """Two processes run add_message.py unchanged; each reports when it is about to open the file for writing (it has read by then) and waits for its turn."""
    p = TMP + '/two.json'; json.dump(EIGHT, open(p, 'w'), indent=1); steps = []; wait = CHILD.replace("    f = real(path, mode, *a, **k)\n    if mode == 'w':", "    if mode == 'w': os.write(1, b'has read\\n'); sys.stdin.readline()\n    f = real(path, mode, *a, **k)\n    if False:")
    def child(who, title): c = subprocess.Popen([sys.executable, '-c', wait.replace("'Karim', 'Money back'", repr(who) + ', ' + repr(title)), HERE, p], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True); assert c.stdout.readline() == 'has read\n'; return c
    size = lambda: len(json.load(open(p))); a = child('Emma', 'Cooking rice'); steps.append(f"Emma's request reads {size()} messages"); b = child('Karim', 'Money back'); steps.append(f"Karim's request reads {size()} messages")
    exits = []
    for c, who in ((a, 'Emma'), (b, 'Karim')): c.communicate('go\n'); exits.append(c.returncode); steps.append(f"{who}'s request writes {size()} messages")
    end = json.load(open(p)); os.remove(p); return {'steps': steps, 'messages at the end': len(end), 'messages expected': 10, 'the last one': end[-1], "Emma's message is there": any(m['user_name'] == 'Emma' and m['id'] == 9 for m in end), 'exit codes of the two writers': exits}


if __name__ == '__main__':
    for name in sys.argv[1:] or ['grow', 'kill', 'two']: r = globals()[name](); json.dump(r, open(f'{RUNS}/file_{name}.json', 'w'), indent=1, ensure_ascii=False); print(name, json.dumps(r, indent=1, ensure_ascii=False))
