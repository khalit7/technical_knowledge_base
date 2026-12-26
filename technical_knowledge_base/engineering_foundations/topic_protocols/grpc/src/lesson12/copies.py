import collections, json, sys, time
import grpc, chat_pb2, chat_pb2_grpc

addresses = "ipv4:10.0.0.12:9001,10.0.0.13:9001,10.0.0.14:9001"
rule = json.dumps({"loadBalancingConfig": [{"round_robin": {}}]})
options = []
if "round_robin" in sys.argv:
    options = [("grpc.service_config", rule)]

channel = grpc.insecure_channel(addresses, options=options)
grpc.channel_ready_future(channel).result(timeout=5)
time.sleep(0.3)   # so that all its connections are open
model = chat_pb2_grpc.ModelStub(channel)
question = chat_pb2.Question(text="What colour is the sky?")

# all twelve at once
calls = [model.Ask.future(question, timeout=5) for _ in range(12)]
print(dict(collections.Counter(call.result().copy for call in calls)))
