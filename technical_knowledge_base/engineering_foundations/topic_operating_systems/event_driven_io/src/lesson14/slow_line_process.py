import asyncio, concurrent.futures, time

def report():
    return sum(i * i for i in range(40_000_000))

async def one_job(name):
    for step in range(4):
        await asyncio.sleep(0.5)
        print(f"{time.time() - start:.1f} s  {name}: step {step}")

async def slow_job(helpers):
    await asyncio.sleep(0.7)
    await asyncio.get_running_loop().run_in_executor(helpers, report)
    print(f"{time.time() - start:.1f} s  report done")

async def main():
    global start
    helpers = concurrent.futures.ProcessPoolExecutor(1)
    await asyncio.get_running_loop().run_in_executor(helpers, int)
    start = time.time()
    await asyncio.gather(one_job("job A"), one_job("job B"), slow_job(helpers))

if __name__ == "__main__":
    asyncio.run(main())
