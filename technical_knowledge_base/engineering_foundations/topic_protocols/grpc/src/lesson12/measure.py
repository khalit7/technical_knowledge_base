"""Every run of lesson 12. usage (through run.sh): measure.py [names]. Writes /out/<name>.json and prints a short form."""
import collections, json, os, random, re, statistics, sys, time
from netw import *
med = statistics.median; OUT = {}; HOME = '/run/world/l12'; Q23 = 'What colour is the sky?'
def run(name):
    def deco(f): OUT[name] = f; return f
    return deco
V2, V3 = 'message Question { string text = 1; int32 max_pieces = 2; }', 'message Question { string text = 1; int32 priority = 2; }'; V1 = 'message Question { string text = 1; }'
PROTOC = 'python -m grpc_tools.protoc -I. --python_out=. --grpc_python_out=. chat.proto'
def folder(w, name, line=V1):
    """a folder with the programs of the lesson and the code generated from chat.proto (with another line for Question)"""
    d = f'{HOME}/{name}'
    if os.path.exists(d): return d
    os.makedirs(d); [open(f'{d}/{f}', 'w').write(open('/mine/' + f).read()) for f in os.listdir('/mine') if f.endswith(('.py', '.proto')) and f != 'measure.py']
    t = open(d + '/chat.proto').read(); assert V1 in t; open(d + '/chat.proto', 'w').write(t.replace(V1, line))
    for p in ('chat.proto', 'checker.proto'): o = w.run('app', f'cd {d} && ' + PROTOC.replace('chat.proto', p)); assert not o.code, o
    return d
def up(w, c, script, *a, port=9001, d='one'):
    """starts one program of that folder on computer c and waits for its port; its lines are in w.log(name)"""
    n = f'{script}@{c}'; os.path.exists(f'{HOME}/{d}') or folder(w, d); w.procs[n] = p = w.spawn(c, ['sh', '-c', f'cd {HOME}/{d} && exec python {script} ' + ' '.join(map(str, a))], log=f'{RUN}/log/{n}.log'); w.wait(c, port, None, p, n); return n
def ask(w, *a, c='app', d='one', timeout=60):
    o = w.run(c, f'cd {HOME}/{d} && python client.py ' + ' '.join(shlex.quote(str(x)) for x in a), timeout); assert not o.code, str(o); return [json.loads(l) for l in o.out.splitlines()]
KIND = {0: 'DATA', 1: 'HEADERS', 3: 'RST_STREAM', 4: 'SETTINGS', 6: 'PING', 7: 'GOAWAY', 8: 'WINDOW_UPDATE'}
def frames(rows, server='model'):
    """the HTTP/2 frames of one connection, in the order in which their last byte passed: [ms, from, number, kind, flags, bytes without the 9, content]"""
    import hpack; out = []
    for side in (0, 1):
        buf, D, seen = b'', hpack.Decoder(), 0
        for r in rows:
            if not r['data'] or (r['frm'] == server) != bool(side) or r.get('again'): continue
            buf += r['payload']
            if not side and not seen: assert buf[:24] == b'PRI * HTTP/2.0\r\n\r\nSM\r\n\r\n', buf[:24]; buf = buf[24:]; seen = 1
            while len(buf) >= 9 and len(buf) >= 9 + int.from_bytes(buf[:3], 'big'):
                n, k, fl, sid = int.from_bytes(buf[:3], 'big'), buf[3], buf[4], int.from_bytes(buf[5:9], 'big') & 0x7fffffff; b = buf[9:9 + n]; buf = buf[9 + n:]
                txt = [[str(a if isinstance(a, str) else a.decode()), str(v if isinstance(v, str) else v.decode())] for a, v in D.decode(b, raw=True)] if k == 1 else b.hex(' ')
                out.append([r['t'], 'server' if side else 'client', sid, KIND.get(k, k), fl, n, txt])
    return sorted(out, key=lambda f: f[0])
def show(F):
    for f in F: print(f'{f[0]:7.1f} {f[1]:<7} {f[2]:>3} {f[3]:<13} flags {f[4]} {f[5]:>4}  {f[6] if f[3] in ("HEADERS", "DATA") else ""}')

@run('first')
def _(w):
    """the lesson's programs as printed: generate, serve, ask, look, pieces"""
    d = f'{HOME}/by_hand'; os.makedirs(d); [open(f'{d}/{f}', 'w').write(open('/mine/' + f).read()) for f in ('chat.proto', 'serve.py', 'ask.py', 'look.py', 'pieces.py')]; out = {}
    o = w.run('app', f'cd {d} && {PROTOC} && ls'); out['ls'] = o.out; print(o); w.procs['s'] = p = w.spawn('model', ['sh', '-c', f'cd {d} && exec python serve.py'], log=f'{RUN}/log/s.log'); w.wait('model', 9001, None, p, 's')
    for f in ('ask', 'look', 'pieces'): o = w.run('app', f'cd {d} && python {f}.py'); assert not o.code, o; out[f] = o.out; print(o)
    w.stop('s'); return out

@run('wire')
def _(w):
    """one call over a new connection, frame by frame; the second call on the same connection; a method that does not exist; a streamed answer that breaks"""
    out = {}; up(w, 'model', 'serve.py')
    for name, a in (('two asks', ('ask', 2, 2)), ('pieces', ('pieces',)), ('unknown', ('unknown',))):
        cap = w.capture('app', filt='tcp port 9001'); r = ask(w, *a); rows = cap.stop(); ports = {x['sport'] for x in rows if x['frm'] == 'app' and x['data']}
        P = max(ports, key=lambda p: sum(x['data'] for x in rows if x.get('sport') == p or x.get('dport') == p)); F = frames([x for x in rows if P in (x['sport'], x['dport'])]); out[name] = {'said': r, 'frames': F}; print('---', name, r); show(F)
    w.stop('serve.py@model'); up(w, 'model', 'serve_fail.py'); cap = w.capture('app', filt='tcp port 9001'); r = ask(w, 'pieces'); rows = cap.stop(); P = [x['sport'] for x in rows if x['frm'] == 'app' and x['data'] > 40 and b'chat' in x['payload'] or x['frm'] == 'app' and x['data'] > 60]
    F = frames([x for x in rows if P[-1] in (x['sport'], x['dport'])]); out['breaks'] = {'said': r, 'frames': F}; print('--- breaks', r); show(F); w.stop('serve_fail.py@model'); return out

@run('curl')
def _(w):
    """the same call without any gRPC library"""
    up(w, 'model', 'serve.py'); C = [r"printf '\x00\x00\x00\x00\x19\x0a\x17What colour is the sky?' > question.bin", "curl -s --http2-prior-knowledge http://10.0.0.12:9001/chat.Model/Ask -H 'content-type: application/grpc' -H 'te: trailers' --data-binary @question.bin -D - -o answer.bin", 'od -An -tx1 answer.bin']
    os.makedirs(HOME + '/curl'); R = [[c, str(w.run('app', ['bash', '-c', f'cd {HOME}/curl && {c}']))] for c in C]; [print(*x, sep='\n') for x in R]; w.stop('serve.py@model'); return R

@run('pieces')
def _(w):
    up(w, 'model', 'serve.py'); R = [ask(w, 'pieces')[0]['got'] for _ in range(5)]; A = [ask(w, 'ask', 2, 2)[1]['ms'] for _ in range(5)]; w.stop('serve.py@model'); print(R, A); return {'pieces': R, 'ask': A}

@run('contracts')
def _(w):
    """the reader's and the writer's contracts differ: 1 only text; 2 with max_pieces = 2; 3 max_pieces removed and priority = 2"""
    out = {}; folder(w, 'one'); folder(w, 'two', V2); folder(w, 'three', V3); T = {'text': Q23}
    for name, d, server, reader, q in (('2 to 2', 'two', 'serve_max.py', 'two', {'max_pieces': 3}), ('1 to 2', 'one', 'serve_max.py', 'two', {}), ('2 to 1', 'two', 'serve.py', 'one', {'max_pieces': 3}), ('3 to 2', 'three', 'serve_max.py', 'two', {'priority': 1}), ('3 to 2, not set', 'three', 'serve_max.py', 'two', {'priority': 0})):
        n = up(w, 'model', server, d=reader); r = ask(w, 'send', json.dumps(T | q), d=d)[0]; out[name] = r | {'log': w.log(n).strip()}; w.stop(n); print(name, out[name])
    d = HOME + '/reserved'; os.makedirs(d); t = 'syntax = "proto3";\npackage chat;\n\nmessage Question {\n  reserved 2;\n  string text = 1;\n  int32 priority = 2;\n}\n'; open(d + '/chat.proto', 'w').write(t); o = w.run('app', f'cd {d} && {PROTOC}'); out['reserved'] = {'file': t, 'out': str(o), 'code': o.code}; print(o); return out

@run('sizes')
def _(w):
    """bytes in protobuf and in JSON (no spaces): text, whole numbers, numbers with a point"""
    d = HOME + '/sizes'; os.makedirs(d); open(d + '/s.proto', 'w').write('syntax = "proto3";\nmessage T { string text = 1; }\nmessage I { repeated int32 ids = 1; }\nmessage F { repeated float values = 1; }\nmessage N { int32 a = 1; sint32 b = 2; int32 c = 16; }\n')
    code = r'''
import json, random, struct, s_pb2 as s
r = random.Random(12); J = lambda o: len(json.dumps(o, separators=(',', ':')).encode()); letters = ('What colour is the sky? ' * 500)[:10000]; f32 = lambda x: struct.unpack('f', struct.pack('f', x))[0]
ids = [r.randrange(200000) for _ in range(1000)]; v = [f32(r.gauss(0, .03)) for _ in range(1000)]; short = [float(f'{x:.9g}') for x in v]; assert [f32(x) for x in short] == v
print(json.dumps({'question': [len(s.T(text=letters[:23]).SerializeToString()), J({'question': letters[:23]})], 'text': [len(s.T(text=letters).SerializeToString()), J({'question': letters})], 'ids': [len(s.I(ids=ids).SerializeToString()), J({'ids': ids})], 'floats': [len(s.F(values=v).SerializeToString()), J({'values': short})],
 'first ids': ids[:3], 'first floats': short[:3], 'numbers': {k: m.SerializeToString().hex(' ') for k, m in {'a=1': s.N(a=1), 'a=127': s.N(a=127), 'a=128': s.N(a=128), 'a=300': s.N(a=300), 'a=100000': s.N(a=100000), 'a=-1': s.N(a=-1), 'b=-1': s.N(b=-1), 'c=1': s.N(c=1), 'a=0': s.N(a=0)}.items()}}))'''
    o = w.run('app', ['sh', '-c', f'cd {d} && python -m grpc_tools.protoc -I. --python_out=. s.proto && python -c "$0"', code]); print(o); return json.loads(o.out)

@run('deadline')
def _(w):
    """the app asks the model with 270 ms, five times; then the checker in between, with and without passing the rest on; then from the laptop, 40 ms away"""
    out = {}; n = up(w, 'model', 'serve.py'); R = []
    for _ in range(5): k = len(w.log(n)); r = ask(w, 'ask', 1, .27)[0]; time.sleep(.5); R.append(r | {'model': w.log(n)[k:].strip()})
    out['270'] = R; print(R); k = len(w.log(n)); out['2 s'] = ask(w, 'ask', 1, 2); out['2 s model'] = w.log(n)[k:].strip()
    for how in ('pass_on', 'alone'):
        c = up(w, 'app', 'check.py', how, port=9002); L = []
        for _ in range(6):
            k, j = len(w.log(n)), len(w.log(c)); cap = w.capture('model', filt='tcp port 9001'); r = ask(w, 'checked', '10.0.0.11:9002', .43)[0]; time.sleep(.3); rows = cap.stop()
            L.append(r | {'checker': w.log(c)[j:].strip(), 'model': w.log(n)[k:].strip()})
            if not L[1:]: up_ = [x for x in rows if x['data']]; P = up_[0]['sport'] if up_[0]['frm'] == 'app' else up_[0]['dport']; out[how + ' frames'] = frames([x for x in rows if P in (x['sport'], x['dport'])])
        out[how] = L[1:]; [print(how, x) for x in L]; show(out[how + ' frames'])
        if how == 'pass_on':
            F = []
            for _ in range(5): k, j = len(w.log(n)), len(w.log(c)); r = ask(w, 'checked', '203.0.113.11:9002', .43, c='laptop')[0]; time.sleep(.3); F.append(r | {'checker': w.log(c)[j:].strip(), 'model': w.log(n)[k:].strip()})
            out['from the laptop'] = F; [print('laptop', x) for x in F]
        w.stop(c)
    w.stop(n); return out

NGINX = '''worker_processes 1; pid /run/world/state/n12.pid; error_log /run/world/log/n12.log warn; load_module /usr/lib/nginx/modules/ngx_stream_module.so; events { worker_connections 256; }
stream { upstream m { server 10.0.0.12:9001; server 10.0.0.13:9001; server 10.0.0.14:9001; } server { listen 9101; proxy_pass m; } }
http { access_log off; upstream g { server 10.0.0.12:9001; server 10.0.0.13:9001; server 10.0.0.14:9001; keepalive 8; } server { listen 9102; http2 on; location / { grpc_pass grpc://g; } } }
'''
@run('copies')
def _(w):
    """twelve questions, three copies of the model, each works on four at a time. Five runs each"""
    N = [up(w, c, 'serve.py', c) for c in ('model', 'model2', 'model3')]; open('/run/world/state/n12.conf', 'w').write(NGINX); w.procs['n12'] = p = w.spawn('front', ['nginx', '-c', '/run/world/state/n12.conf', '-g', 'daemon off;'], log='/run/world/log/n12o.log'); w.wait('front', 9101, None, p, 'n12o')
    three = 'ipv4:10.0.0.12:9001,10.0.0.13:9001,10.0.0.14:9001'; out = {'nginx': NGINX}
    for name, to, rule in (('three addresses, nothing said', three, 'default'), ('three addresses, round_robin', three, 'round_robin'), ('balancer per connection', '10.0.0.10:9101', 'default'), ('balancer per connection, a new channel each', '10.0.0.10:9101', 'anew'), ('balancer per call', '10.0.0.10:9102', 'default'), ('balancer per connection, round_robin', '10.0.0.10:9101', 'round_robin'), ('one copy only', '10.0.0.12:9001', 'default')):
        for how in ('together', 'in_turn'):
            cap = w.capture('app', filt='tcp[tcpflags] & (tcp-syn|tcp-ack) == tcp-syn'); R = [ask(w, 'copies', to, rule, how)[0]['out'] for _ in range(5 if how == 'together' else 1)]; opened = len(cap.stop()); out[f'{name}, {how}'] = {'runs': R, 'connections opened, all runs': opened}
            for r in R: print(f'{name}, {how}:', dict(sorted(collections.Counter(x[1] for x in r).items())), 'last', max(x[2] for x in r), 'opened', opened)
    [w.stop(n) for n in N + ['n12']]; return out

@run('errors')
def _(w):
    """nobody listens; a method that the server does not have; the deadline; the model dies after the work"""
    out = {}; folder(w, 'one'); w._in('model', "nft 'add table ip x; add chain ip x i { type filter hook input priority 0; }; add rule ip x i tcp dport 9001 drop'"); out['silence, 45 s'] = ask(w, 'ask', 1, 45)[0]; w._in('model', 'nft delete table ip x'); out['nobody'] = [ask(w, 'ask', 1, 2)[0] for _ in range(5)]; n = up(w, 'model', 'serve.py'); out['unknown'] = ask(w, 'unknown')[0]; out['deadline'] = ask(w, 'ask', 1, .27)[0]; w.stop(n)
    n = up(w, 'model', 'serve_fail.py'); out['dies'] = ask(w, 'ask', 1, 2)[0] | {'model': w.log(n).strip()}; w.procs.pop(n)
    w._in('model', "nft 'add table ip x; add chain ip x i { type filter hook input priority 0; }; add rule ip x i tcp dport 9001 drop'"); out['silence'] = ask(w, 'ask', 1, 2)[0]; w._in('model', 'nft delete table ip x')
    [print(k, v) for k, v in out.items()]; return out

@run('box')
def _(w):
    """random messages for the live box, written and read by the protobuf library: text, a number and its field number; the reader knows text = 1 and max_pieces = 2"""
    from google.protobuf import descriptor_pb2 as D, descriptor_pool, message_factory
    def cls(name, n, field):
        f = D.FileDescriptorProto(name=name + '.proto', package=name, syntax='proto3'); m = f.message_type.add(name='Question'); m.field.add(name='text', number=1, type=9, label=1); m.field.add(name=field, number=n, type=5, label=1); P = descriptor_pool.DescriptorPool(); P.Add(f); return message_factory.GetMessageClass(P.FindMessageTypeByName(name + '.Question'))
    R = cls('old', 2, 'max_pieces'); C = {n: cls(f'new{n}', n, 'priority') for n in range(2, 21)}; r = random.Random(12); out = []
    for i in range(1500):
        t = ''.join(r.choice('What colour is the sky? üé€中😀') for _ in range(r.choice((0, 1, 5, 23, 40, 60)))); v = r.choice((0, 1, 2, 3, 5, 127, 128, 300, 16383, 16384, r.randrange(100001), 100000)); n = r.randrange(2, 21) if i % 3 else 2
        b = C[n](text=t, priority=v).SerializeToString(); o = R.FromString(b); out.append([t, v, n, b.hex(), o.text, o.max_pieces])
    print(len(out), out[0]); return out

@run('programs')
def _(w):
    """the other programs that the page prints: careful.py, copies.py, a typing mistake; and the header with the time left"""
    out = {}; N = [up(w, c, 'serve.py', c) for c in ('model', 'model2', 'model3')]; d = f'{HOME}/one'
    for k, c in (('careful', 'careful.py'), ('copies', 'copies.py'), ('copies round_robin', 'copies.py round_robin'), ('typo', 'typo.py')):
        cap = w.capture('app', filt='tcp port 9001'); o = w.run('app', f'cd {d} && python {c}'); rows = cap.stop(); out[k] = str(o); print(c, '->', o)
        if k == 'careful': out['frames'] = frames(rows); show(out['frames'])
    [w.stop(n) for n in N]; return out

if __name__ == '__main__':
    with World('app', 'model', 'model2', 'model3', 'front') as w:
        w.run('app', 'true')
        for n in sys.argv[1:] or OUT:
            print(f'\n=== {n}: {(OUT[n].__doc__ or "").strip()}'); r = OUT[n](w); json.dump(r, open(f'/out/{n}.json', 'w'), ensure_ascii=False, indent=None if n == 'box' else 1)
