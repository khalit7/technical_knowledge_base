"""A SIGTERM for a program that sleeps in an asyncio event loop. python3 loop_signal.py plain|loop
plain: signal.signal, and the handler sets an asyncio.Event. loop: loop.add_signal_handler does the same. Nothing else happens in the loop for 3 s."""
import asyncio, os, signal, sys, threading, time

async def main(way):
    loop, stop = asyncio.get_running_loop(), asyncio.Event()
    if way == "plain":
        signal.signal(signal.SIGTERM, lambda number, frame: (print(f"handler ran after {time.monotonic() - sent:.1f} s"), stop.set()))
    else:
        loop.add_signal_handler(signal.SIGTERM, stop.set)
    loop.call_later(3, lambda: None)
    def send():
        global sent
        time.sleep(0.5); sent = time.monotonic(); os.kill(os.getpid(), signal.SIGTERM)
    threading.Thread(target=send).start()
    await stop.wait()
    print(f"{way}: the waiting task went on {time.monotonic() - sent:.1f} s after the signal; wakeup descriptor set: {signal.set_wakeup_fd(-1) != -1}")

asyncio.run(main(sys.argv[1]))
