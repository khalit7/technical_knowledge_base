import sys, time
from concurrent import futures
import grpc, chat_pb2, chat_pb2_grpc

NAME = sys.argv[1] if len(sys.argv) > 1 else "model"
PIECES = ["The", " sky", " is", " blue", "."]

def write(context):
    start = time.monotonic()
    for i, piece in enumerate(PIECES):
        while time.monotonic() < start + 0.2 + 0.05 * i:    # the "work"
            if not context.is_active():    # nobody waits any more
                print("stopped after", i, "pieces", flush=True)
                return
            time.sleep(0.002)
        yield piece
    print("wrote all", len(PIECES), "pieces", flush=True)

class Model(chat_pb2_grpc.ModelServicer):
    def Ask(self, question, context):
        return chat_pb2.Answer(text="".join(write(context)), copy=NAME)

    def AskPieces(self, question, context):
        for piece in write(context):
            yield chat_pb2.Piece(text=piece)

server = grpc.server(futures.ThreadPoolExecutor(max_workers=4))
chat_pb2_grpc.add_ModelServicer_to_server(Model(), server)
server.add_insecure_port("0.0.0.0:9001")
server.start()
server.wait_for_termination()
