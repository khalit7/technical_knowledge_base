"""Twenty questions at once with httpx, answered word by word, twice: ms until the last word of the last answer.   python streamed.py 1|2"""
import asyncio, json, sys, time
import httpx

async def main():
    async with httpx.AsyncClient(base_url="https://chat.test", http2=sys.argv[1] == "2") as client:
        async def one():
            async with client.stream("POST", "/v1/messages", json={"question": "What colour is the sky?", "stream": True}) as answer:
                async for _ in answer.aiter_bytes(): pass
        took = []
        for _ in range(2):
            start = time.perf_counter(); await asyncio.gather(*[one() for _ in range(20)]); took.append(round((time.perf_counter() - start) * 1000))
            await asyncio.sleep(.5)
        print(json.dumps(took))

asyncio.run(main())
