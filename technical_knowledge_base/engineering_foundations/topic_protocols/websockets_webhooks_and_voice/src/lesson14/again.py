"""A connection breaks after three words. The program opens a new one and listens for two seconds."""
import asyncio, json
from websockets.asyncio.client import connect

async def main():
    async with connect("ws://chat.test/v1/live") as ws:
        await ws.send(json.dumps({"question": "Tell me everything about the sky."}))
        for _ in range(3): print("got", await ws.recv())
        ws.transport.abort()
    print("the connection is broken; a new one is open")
    async with connect("ws://chat.test/v1/live") as ws:
        try: print("got", await asyncio.wait_for(ws.recv(), 2))
        except TimeoutError: print("two seconds: nothing came")

asyncio.run(main())
