"""A model that breaks: 'abort' ends a streamed answer after two pieces with a status; 'die' notes that it has done the work and then stops as a whole program."""
import os, sys, time
from concurrent import futures
import grpc, chat_pb2, chat_pb2_grpc

class Model(chat_pb2_grpc.ModelServicer):
    def Ask(self, question, context):
        time.sleep(0.4); print("the answer is written", flush=True); os._exit(1)

    def AskPieces(self, question, context):
        time.sleep(0.2); yield chat_pb2.Piece(text="The")
        time.sleep(0.05); yield chat_pb2.Piece(text=" sky")
        time.sleep(0.05); context.abort(grpc.StatusCode.INTERNAL, "model out of memory")

server = grpc.server(futures.ThreadPoolExecutor(max_workers=4))
chat_pb2_grpc.add_ModelServicer_to_server(Model(), server)
server.add_insecure_port("0.0.0.0:9001")
server.start()
server.wait_for_termination()
