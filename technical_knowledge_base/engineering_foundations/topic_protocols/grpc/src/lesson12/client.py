"""The other callers of the lesson, one job each: client.py <job> [arguments]. Prints one line of JSON (or several)."""
import json, sys, threading, time
import grpc, chat_pb2, chat_pb2_grpc
JOB, A = sys.argv[1], sys.argv[2:]
Q = lambda **k: chat_pb2.Question(**(k or {'text': 'What colour is the sky?'}))
stub = lambda to='10.0.0.12:9001', opt=(): chat_pb2_grpc.ModelStub(grpc.insecure_channel(to, options=list(opt)))
ms = lambda t: round((time.perf_counter() - t) * 1000, 1)
say = lambda **k: print(json.dumps(k), flush=True)
def tried(f):
    t = time.perf_counter()
    try: r = f(); return {'ms': ms(t), 'answer': getattr(r, 'text', r)}
    except grpc.RpcError as e: return {'ms': ms(t), 'code': e.code().name, 'details': e.details()}
if JOB == 'ask':                                         # n questions one after the other over one channel, all with the same limit (seconds, or none)
    m = stub(); L = None if A[1] == 'none' else float(A[1]); [say(**tried(lambda: m.Ask(Q(), timeout=L))) for _ in range(int(A[0]))]
if JOB == 'send':                                        # one question with the fields given as JSON
    say(sent=(q := Q(**json.loads(A[0]))).SerializeToString().hex(' '), **tried(lambda: stub().Ask(q, timeout=5)))
if JOB == 'pieces':
    m = stub(); grpc.channel_ready_future(grpc.insecure_channel('10.0.0.12:9001')).result(5); t = time.perf_counter(); got = []
    try:
        for p in m.AskPieces(Q(), timeout=2): got.append([ms(t), p.text])
        say(got=got)
    except grpc.RpcError as e: say(got=got, ms=ms(t), code=e.code().name, details=e.details())
if JOB == 'unknown':                                     # a method that this server does not have, called as generated code would do it
    c = grpc.insecure_channel('10.0.0.12:9001'); f = c.unary_unary('/chat.Model/Summarise', request_serializer=chat_pb2.Question.SerializeToString, response_deserializer=chat_pb2.Answer.FromString); say(**tried(lambda: f(Q(), timeout=2)))
if JOB == 'checked':                                     # the checker, which asks the model; A: address, limit
    import checker_pb2_grpc; c = grpc.insecure_channel(A[0]); grpc.channel_ready_future(c).result(5); m = checker_pb2_grpc.CheckerStub(c); say(**tried(lambda: m.Ask(Q(), timeout=float(A[1])))); time.sleep(.6)
if JOB == 'copies':                                      # A: address, rule (default, round_robin or anew), together or in_turn. Twelve questions; who answered, and when
    to, rule, how = A; opt = [('grpc.service_config', '{"loadBalancingConfig":[{"%s":{}}]}' % rule)] if rule == 'round_robin' else []
    make = lambda: grpc.insecure_channel(to, options=opt + ([('grpc.use_local_subchannel_pool', 1)] if rule == 'anew' else [])); c = make(); m = chat_pb2_grpc.ModelStub(c); grpc.channel_ready_future(c).result(5); time.sleep(.3); out = []
    def one(i):
        a = (chat_pb2_grpc.ModelStub(make()) if rule == 'anew' else m).Ask(Q(), timeout=10); out.append([i, a.copy, ms(t)])
    t = time.perf_counter()
    if how == 'together': T = [threading.Thread(target=one, args=(i,)) for i in range(1, 13)]; [x.start() for x in T]; [x.join() for x in T]
    else: [one(i) for i in range(1, 13)]
    say(out=out)
