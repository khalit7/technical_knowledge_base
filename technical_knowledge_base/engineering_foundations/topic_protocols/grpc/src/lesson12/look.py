import json
import chat_pb2

question = chat_pb2.Question(text="What colour is the sky?")
data = question.SerializeToString()
print(len(data), "bytes:", data.hex(" "))

as_json = json.dumps({"question": question.text}, separators=(",", ":"))
print(len(as_json), "bytes:", as_json)

print(chat_pb2.Question.FromString(data).text)
