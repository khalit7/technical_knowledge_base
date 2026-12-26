"""The model stand-in again, this time over gRPC on port 9001. It notices when the caller no longer waits.  Argument: the name it answers with."""
import json, sys, time
from concurrent.futures import ThreadPoolExecutor
import grpc
from grpc_code import pb, rpc
NAME = sys.argv[1] if len(sys.argv) > 1 else 'model'


class Model(rpc.ModelServicer):
    def pieces(s, context):
        o = json.load(open('/run/world/state/model.json')); start = time.monotonic()
        for i, p in enumerate(o['pieces']):
            while (left := start + (o['first_ms'] + i * o['gap_ms']) / 1000 - time.monotonic()) > 0:
                if not context.is_active(): print(f'{NAME}: nobody waits any more, stopped after {i} pieces', flush=True); return
                time.sleep(min(left, .01))
            yield p
    def Ask(s, q, context):
        left = context.time_remaining(); note = f' (it was given {left * 1000:.0f} ms)' if left and left < 1e6 else ''; text = ''.join(s.pieces(context))
        if context.is_active(): print(f'{NAME}: answered{note}', flush=True)
        return pb.Answer(**{'text': text, 'from': NAME})
    def AskPieces(s, q, context):
        for p in s.pieces(context): yield pb.Piece(text=p)


if __name__ == '__main__':
    g = grpc.server(ThreadPoolExecutor(16)); rpc.add_ModelServicer_to_server(Model(), g); g.add_insecure_port('0.0.0.0:9001'); g.start(); g.wait_for_termination()
