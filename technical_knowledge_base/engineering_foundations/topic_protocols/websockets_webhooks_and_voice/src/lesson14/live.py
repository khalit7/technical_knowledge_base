import asyncio, json
from websockets.asyncio.server import serve

TEXT = ("The sky is blue because the air scatters the light of the sun, "
        "and blue light is scattered far more than red light. In the evening "
        "the light has a longer way through the air, so more of the blue is "
        "gone, and red remains.")

async def answer(ws):
    n = 0
    try:
        await asyncio.sleep(0.2)               # the model thinks
        for word in TEXT.split():
            await ws.send(json.dumps({"text": word}))
            n += 1
            await asyncio.sleep(0.05)
        await ws.send(json.dumps({"done": n}))
    except asyncio.CancelledError:             # somebody said stop
        await ws.send(json.dumps({"stopped after": n}))

async def talk(ws):                            # runs once for each connection
    writing = None
    async for message in ws:                   # listens all the time
        message = json.loads(message)
        if "question" in message:
            writing = asyncio.create_task(answer(ws))
        if "stop" in message and writing:
            writing.cancel()

async def main():
    async with serve(talk, "0.0.0.0", 8001, origins=["https://chat.test", None]):
        await asyncio.Future()                 # wait for ever

asyncio.run(main())
