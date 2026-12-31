# the runs of the last check, in the lab's container: a short read and the end, close() with a copy open, a forked helper that keeps connections, which calls give up the GIL, the helper process with every start method,
# py-spy and faulthandler on a loop that is held up. all_ready.py and collector_free.py ran in the virtual machine (out/memory_collector.txt)
export PYTHONDONTWRITEBYTECODE=1
for f in short_read close_copy pool_inherit gil_calls; do echo "=== $f"; python3 more/$f.py 2>&1; done
echo "=== helper_process"; for m in fork forkserver spawn; do echo "- $m"; sed "s/^    asyncio.run/    import multiprocessing; multiprocessing.set_start_method(\"$m\"); asyncio.run/" slow_line_process.py > /tmp/p.py; python3 /tmp/p.py 2>&1 | grep "job A\|report\|Error"; done
sed 's/40_000_000/200_000_000/' slow_line.py > /tmp/s.py; cd /tmp
echo "=== pyspy"; python3 s.py > /dev/null & sleep 2.5; py-spy dump --pid $! | grep -v Process; kill $!; wait 2>/dev/null
echo "=== faulthandler"; (echo 'import faulthandler, signal; faulthandler.register(signal.SIGUSR1)'; cat s.py) > f.py; python3 f.py > /dev/null 2> e & sleep 2.5; kill -USR1 $!; sleep .3; kill $!; wait 2>/dev/null; head -4 e
echo "=== end"
