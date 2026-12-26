import sys, time
from concurrent import futures
import grpc, chat_pb2_grpc, checker_pb2_grpc

PASS_ON = sys.argv[1] == "pass_on"
model = chat_pb2_grpc.ModelStub(grpc.insecure_channel("10.0.0.12:9001"))

class Checker(checker_pb2_grpc.CheckerServicer):
    def Ask(self, question, context):
        time.sleep(0.1)                    # looks at the question: 100 ms
        left = context.time_remaining()    # in seconds
        print(f"left {left * 1000:.0f} ms", flush=True)
        if PASS_ON:
            return model.Ask(question, timeout=left)
        return model.Ask(question)

server = grpc.server(futures.ThreadPoolExecutor(max_workers=4))
checker_pb2_grpc.add_CheckerServicer_to_server(Checker(), server)
server.add_insecure_port("0.0.0.0:9002")
server.start()
server.wait_for_termination()
