# Lesson 14, One thread, thousands of waits: plan

Question: how does one thread serve 10,000 connections? Slogan: do not wait for one; ask which are ready. Goes on from lesson 3 (an empty pipe lets the reader sleep) and 12 (threads, GIL).
Puzzle: a collector with 10,000 jobs works with one thread and 0.7 MB, but one line with a slow report delays the lines of all others by a second. Solved in sections 4 and 8 and in the summary.

| # | Core idea | Worked instance | Evidence (lesson14/out) |
|---|---|---|---|
| 1 | A read waits for one | three jobs, job A slow | one_by_one |
| 2 | A thread for each | 10,000 threads: 368 MB, longest wait 1 ms | a_thread_each, threads_*, loop_* |
| 3 | Not yet | EAGAIN; 5 million questions; 80 by hand | not_yet, in_circles, full_pipe |
| 4 | Ready: poll | 6 questions; 3 answers by hand | ask_poll, poll_trace, select |
| 5 | epoll | looks counted, one question timed | epoll_trace, walk_*, cost |
| 6 | The event loop | loop.py; asyncio traced | loop, loop_reset, asyncio_trace, await_ready |
| 7 | Level and edge | 10 bytes, read 4 | edge |
| 8 | What stops a loop | report in the loop, a thread, a process; files | slow_line, slow_line_thread, slow_line_process, debug, wake, a_file, file, coldfile, loop_10000_*, gil, gil_first |
| 9 | io_uring | 16,384 reads, 512 calls; refused in a container | uring, guest_uring, uringtime |
| 10 | Thread, process or loop | decision table | |

Tempting wrong ideas: read in a better order; many sleeping threads slow the computer; sleep between the rounds; ready means a whole message; await reads in the background; poll is bad; a loop is faster than threads.
Not here: how to write asyncio programs (the Python page), the JavaScript loop, TCP, condition variables and deadlock (13), the page cache (15).
Next: lesson 15, where did the file come from the second time, if not from the disk?
