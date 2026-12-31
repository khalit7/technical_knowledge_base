# runs in the lab's container (the PC's kernel 6.8, Python 3.13, Debian 13), every program of the lesson that needs no more than three jobs
export PYTHONDONTWRITEBYTECODE=1
for f in one_by_one a_thread_each not_yet in_circles ask_poll ask_epoll edge a_file slow_line slow_line_thread slow_line_process more/await_ready more/full_pipe; do echo "=== ${f#more/}"; python3 $f.py 2>&1; done
echo "=== poll_trace"; strace -T -e trace=poll python3 ask_poll.py 2>&1 | grep '^poll'
echo "=== epoll_trace"; strace -e trace=epoll_create1,epoll_ctl,epoll_wait python3 ask_epoll.py 2>&1 | grep '^epoll'
two() { sleep 1; python3 send.py "job A" & sleep .5; python3 send.py "job B"; sleep .7; }
echo "=== loop"; python3 -u loop.py > /tmp/o & two; kill $!; kill %1 2>/dev/null; cat /tmp/o
echo "=== loop_reset"; python3 -u loop.py > /tmp/o 2>&1 & sleep 1; python3 send.py "job A" & sleep .3; python3 more/reset.py; sleep 2.2; kill -0 %1 2>/dev/null; pgrep -f "u loop.py" > /dev/null && echo "loop.py is still running"; pkill -f "u loop.py"; cat /tmp/o
echo "=== loop_asyncio"; sed 's/5000/5001/' loop_asyncio.py > /tmp/a.py; sed 's/5000/5001/' send.py > /tmp/s.py; strace -o /tmp/tr -e trace=epoll_create1,socketpair,socket,bind,listen,accept4,recvfrom,epoll_create1,epoll_ctl,epoll_wait,write python3 -u /tmp/a.py > /tmp/o2 & sleep 2; python3 /tmp/s.py "job A"; sleep .5; cat /tmp/o2
echo "=== asyncio_trace"; cat /tmp/tr
echo; echo "=== debug"; PYTHONASYNCIODEBUG=1 python3 slow_line.py 2>&1 | grep -v '^[0-9.]* s'
echo "=== wake"; strace -f -e trace=socketpair,sendto,recvfrom,epoll_wait,epoll_ctl python3 slow_line_thread.py 2>&1 | grep -v 'epoll_wait([0-9]*, \[\], [0-9]*, 0) *= 0'
echo "=== uring"; gcc -O2 -Wall -o /tmp/u uring_ask.c -luring && /tmp/u
echo "=== versions"; python3 -V; gcc --version | head -1; uname -r; ulimit -n; ulimit -s
echo "=== end"
