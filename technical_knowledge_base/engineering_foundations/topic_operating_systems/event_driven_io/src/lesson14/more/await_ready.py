"""Does every await go back to the loop? 20,000 lines are there already; how often does another task run meanwhile? Then the same lines, one at a time."""
import asyncio
runs = 0
async def other():
    global runs
    while True: await asyncio.sleep(0); runs += 1
async def main():
    t = asyncio.create_task(other()); await asyncio.sleep(0.01)
    for wait in (False, True):
        r = asyncio.StreamReader(); before = runs
        if not wait: r.feed_data(b"step 50\n" * 20000)
        for _ in range(20000):
            if wait: asyncio.get_running_loop().call_soon(r.feed_data, b"step 50\n")
            await r.readline()
        print("lines not there yet" if wait else "all lines there", "- another task ran", runs - before, "times")
asyncio.run(main())
