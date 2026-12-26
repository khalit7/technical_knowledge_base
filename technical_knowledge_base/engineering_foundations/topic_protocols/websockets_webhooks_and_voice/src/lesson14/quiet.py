import asyncio, sys, time
from websockets.asyncio.client import connect
from websockets.exceptions import ConnectionClosed

async def main():
    ping = int(sys.argv[1]) or None            # 0: no signs of life
    async with connect("ws://chat.test/v1/live", ping_interval=ping) as ws:
        start = time.perf_counter()
        try:
            await asyncio.wait_for(ws.recv(), 90)
        except ConnectionClosed as error:
            print(f"after {time.perf_counter() - start:.1f} s: {error}")
        except TimeoutError:
            print("after 90 s: still open")

asyncio.run(main())
