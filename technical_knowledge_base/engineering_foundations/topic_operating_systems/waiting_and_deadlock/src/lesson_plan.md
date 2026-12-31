# Lesson 13, Waiting and deadlock: plan

Question: how do threads wait for each other, and why do they sometimes wait for ever? Slogan: sleep until it is true, and always take locks in one order.
Puzzle: `job.py`, a training with a step thread and a saver thread, stands still after step 39 (5 of 5), no error, no CPU time. What is it waiting for, and how do you find out from outside? Solved in section 5 (why) and section 8 (from outside), and in the summary.

| # | Core idea | Worked instance | Evidence |
|---|---|---|---|
| 1 | Ask or sleep | one second of waiting, three ways: looks and CPU time | out/ask, ask_nap, told |
| 2 | Condition variable | a wait in two steps loses the call; `if` against `while` with two consumers | out/lost, natural, if_wait, while_wait |
| 3 | Bounded queue | loader 3 ms, step 7 ms, 2 places, 7 batches: 52 ms; the loader that dies | small_machine.py 13; out/prefetch, ready_made, dead_loader, safe_loader, one_bell |
| 4 | Semaphore | six downloads, 6, 2 and 1 places | out/slots |
| 5 | Deadlock | locks `model` and `log` in opposite order; 6 ways, 2 stuck; four conditions; the reader is the scheduler; two full queues | small_machine.py 13; out/job, twice, two_queues |
| 6 | The cures | one order, one lock at a time, one lock, a time limit (a message, no save) | out/job_order, job_apart, job_one, job_limit |
| 7 | fork with a locked lock | `fork_lock.py`, a DataLoader (10 of 10), lesson 2's frozen worker is at a barrier | out/fork_lock, loader_lock, loader_fork10, fork_warn, fork_after |
| 8 | Reading a hang | state and CPU time, WCHAN, py-spy, the code; faulthandler; gdb in an aside | out/job_hang, waits, loader_look, dead_look, job_watch, gdb |

Tempting wrong ideas: 0% CPU means nothing is wrong; a longer queue is faster; a time limit cures a deadlock; "slow disk, give it time".
Not here: many connections, epoll (14); hangs across GPUs (PyTorch course); deadlock detection in databases (databases course).
Next: lesson 14, can one thread wait for thousands of things at once?
