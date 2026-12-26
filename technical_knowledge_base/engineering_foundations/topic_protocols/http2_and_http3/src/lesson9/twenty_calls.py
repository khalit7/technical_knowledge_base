"""Twenty questions at once with httpx, as a program of ours would do it.   python twenty_calls.py 1|2 [again]"""
import asyncio, json, sys, time
import httpx

async def main():
    async with httpx.AsyncClient(base_url="https://chat.test", http2=sys.argv[1] == "2") as client:
        ask = lambda: client.post("/v1/messages", json={"question": "What colour is the sky?"})
        for _ in range(2 if sys.argv[2:] else 1):
            print("ready", flush=True); sys.stdin.readline(); start = time.perf_counter()
            answers = await asyncio.gather(*[ask() for _ in range(20)])
            print(json.dumps([answers[0].http_version, len(answers), {a.status_code for a in answers} == {200}, round((time.perf_counter() - start) * 1000)]), flush=True)

asyncio.run(main())
