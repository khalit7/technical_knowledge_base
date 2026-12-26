import grpc, chat_pb2, chat_pb2_grpc

model = chat_pb2_grpc.ModelStub(grpc.insecure_channel("10.0.0.12:9001"))
question = chat_pb2.Question(text="What colour is the sky?")
try:
    print(model.Ask(question, timeout=0.27).text)
except grpc.RpcError as error:
    print(error.code().name, "|", error.details())
