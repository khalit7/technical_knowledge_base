"""A model whose contract has a second field in the question: max_pieces, how many word pieces at most (0: no limit)."""
from concurrent import futures
import grpc, chat_pb2, chat_pb2_grpc

PIECES = ["The", " sky", " is", " blue", "."]

class Model(chat_pb2_grpc.ModelServicer):
    def Ask(self, question, context):
        print("max_pieces", question.max_pieces, flush=True)
        return chat_pb2.Answer(text="".join(PIECES[:question.max_pieces or None]), copy="model")

server = grpc.server(futures.ThreadPoolExecutor(max_workers=4))
chat_pb2_grpc.add_ModelServicer_to_server(Model(), server)
server.add_insecure_port("0.0.0.0:9001")
server.start()
server.wait_for_termination()
