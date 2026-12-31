import asyncio, time

def report():
    return sum(i * i for i in range(40_000_000))

async def one_job(name):
    for step in range(4):
        await asyncio.sleep(0.5)
        print(f"{time.time() - start:.1f} s  {name}: step {step}")

async def slow_job():
    await asyncio.sleep(0.7)
    await asyncio.to_thread(report)
    print(f"{time.time() - start:.1f} s  report done")

async def main():
    await asyncio.gather(one_job("job A"), one_job("job B"), slow_job())

start = time.time()
asyncio.run(main())
