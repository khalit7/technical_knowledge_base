"""Lesson 12: the app asks the model over gRPC: the bytes, the pieces, a deadline, and three copies of the model of which one does all the work."""
from netw import *
from by_hand import grpc_bytes
CLIENT = r'''
import sys, time, collections
sys.path.insert(0, '/world/services')
import grpc; from grpc_code import pb, rpc
q = pb.Question(text='What colour is the sky?'); ms = lambda: f'{(time.perf_counter() - t0) * 1000:5.0f} ms'; what = sys.argv[1]
print('the question in protobuf:', q.SerializeToString().hex(' ')) if what == 'ask' else None
if what in ('ask', 'deadline'):
    m = rpc.ModelStub(grpc.insecure_channel('10.0.0.12:9001')); t0 = time.perf_counter()
    if what == 'ask':
        a = m.Ask(q).text; print(ms(), 'Ask:', a); t0 = time.perf_counter()
        for p in m.AskPieces(q): print(ms(), 'piece', repr(p.text))
    else:
        try: m.Ask(q, timeout=.25)
        except grpc.RpcError as e: print(ms(), e.code(), '|', e.details())
        t0 = time.perf_counter(); a = m.Ask(q, timeout=2).text; print(ms(), 'with a deadline of 2 s:', a)
if what == 'copies':
    for rule in ('pick_first', 'round_robin'):
        ch = grpc.insecure_channel('ipv4:10.0.0.12:9001,10.0.0.13:9001,10.0.0.14:9001', options=[('grpc.service_config', '{"loadBalancingConfig":[{"%s":{}}]}' % rule)]); m = rpc.ModelStub(ch); grpc.channel_ready_future(ch).result(5); time.sleep(.3)
        print(f'{rule:<12}', dict(sorted(collections.Counter(getattr(m.Ask(q), 'from') for _ in range(12)).items())))
'''
if __name__ == '__main__':
    head(12, 'gRPC')
    with World('app', 'model', 'model2', 'model3') as w:
        for c in ('model', 'model2', 'model3'): w.serve(c, 'model_grpc.py', c, tcp=9001, name='grpc_' + c)
        print(open(HERE + '/services/chat.proto').read()); cap = w.capture('app', filt='tcp port 9001')
        print(w.run('app', [PY, '-c', CLIENT, 'ask'])); rows = cap.stop(); H = grpc_bytes(); raw = b''.join(r['payload'] for r in rows if r['frm'] == 'app' and r['data'])
        m = bytes.fromhex(H['protobuf'].replace(' ', '')); i = raw.find(m); print(f'by hand {H["protobuf bytes"]} bytes (JSON: {H["JSON bytes"]}); found on the wire after the 5 bytes {raw[i - 5:i].hex(" ")} (not compressed, length {len(m)}), in an HTTP/2 DATA frame {raw[i - 14:i - 5].hex(" ")}')
        i = raw.find(b'/chat.Model/Ask'); print('path in the HTTP/2 headers:', raw[i:i + 15] if i >= 0 else '(compressed)')
        print('\n-- a deadline of 250 ms, the answer needs 400'); print(w.run('app', [PY, '-c', CLIENT, 'deadline'])); print('log of the model:', w.log('grpc_model').strip().splitlines()[-2:])
        print('\n-- twelve questions, three copies'); w.model(first_ms=5, gap_ms=1); print(w.run('app', [PY, '-c', CLIENT, 'copies']))
