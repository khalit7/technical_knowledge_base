"""Twenty questions at once with httpx over HTTP/2, three times on one connection, with a pause of so many seconds between the bursts.   python pause.py 0|1"""
import asyncio, json, sys, time
import httpx

async def main():
    async with httpx.AsyncClient(base_url="https://chat.test", http2=True) as client:
        print("ready", flush=True); sys.stdin.readline(); took = []
        for _ in range(3):
            start = time.perf_counter()
            await asyncio.gather(*[client.post("/v1/messages", json={"question": "What colour is the sky?"}) for _ in range(20)])
            took.append(round((time.perf_counter() - start) * 1000)); await asyncio.sleep(float(sys.argv[1]))
        print(json.dumps([took]), flush=True)

asyncio.run(main())
