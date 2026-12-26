import asyncio, json, time
from websockets.asyncio.client import connect

async def main():
    async with connect("ws://chat.test/v1/live", compression=None) as ws:
        question = {"question": "Tell me everything about the sky."}
        await ws.send(json.dumps(question))
        start, words = time.perf_counter(), 0
        async for message in ws:
            ms = (time.perf_counter() - start) * 1000
            print(f"{ms:4.0f} ms  got  {message}")
            if "text" not in message:          # done, or stopped
                break
            words += 1
            if words == 6:
                await ws.send(json.dumps({"stop": True}))
                print(f"{ms:4.0f} ms  sent stop")

asyncio.run(main())
