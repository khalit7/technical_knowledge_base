import time
from talk import ask, events, message, note, show

stream = events("SendStreamingMessage", message("Paint the sky at noon."))
for event in stream:
    show(event)
    if "task" in event:
        task = event["task"]["id"]
    if "artifactUpdate" in event:
        break
stream.close()                                  # closes the connection
note("you hang up")

show({"GetTask": ask("GetTask", {"id": task})["result"]})
time.sleep(2)
for event in events("SubscribeToTask", {"id": task}):
    show(event)
