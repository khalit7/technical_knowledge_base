import grpc, chat_pb2, chat_pb2_grpc

channel = grpc.insecure_channel("10.0.0.12:9001")
model = chat_pb2_grpc.ModelStub(channel)

question = chat_pb2.Question(text="What colour is the sky?")
answer = model.Ask(question, timeout=2)
print(answer.text)
