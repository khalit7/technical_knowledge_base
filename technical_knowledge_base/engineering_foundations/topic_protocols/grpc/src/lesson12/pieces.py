import time
import grpc, chat_pb2, chat_pb2_grpc

model = chat_pb2_grpc.ModelStub(grpc.insecure_channel("10.0.0.12:9001"))
question = chat_pb2.Question(text="What colour is the sky?")

model.Ask(question, timeout=2)   # opens the connection
start = time.perf_counter()
for piece in model.AskPieces(question, timeout=2):
    ms = (time.perf_counter() - start) * 1000
    print(f"{ms:4.0f} ms  {piece.text!r}")
