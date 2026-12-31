# Lesson 12, Threads, races and locks: plan

Question: why is the counter wrong? Slogan: read, add, write: three chances to be interrupted. Opens part 4, "Doing things at once".
Puzzle: two Python threads count two million lines and get 1.05 to 1.44 million, another number at each start; with `steps += 1` instead of `steps += int(line)` they get 2,000,000 each time. Why wrong, and is the second one safe? Solved in sections 2 (three steps), 4 (lock) and 8 (the GIL is given up at a call), and in the summary. The C form of the puzzle is in section 3.

| # | Core idea | Worked instance | Evidence |
|---|---|---|---|
| 1 | Thread | one variable, changed by a thread and by a forked process | out/shared |
| 2 | Three steps | counter 20, +8, +5: 25 instead of 33; 2 of 20 orders are right; the reader plays the scheduler | world, small_machine.py 12 |
| 3 | Race | race.c line by line; wrong rounds of 3,000 for 10 to 1,000,000 additions; one CPU | out/race, rare, onecpu, starts, starts_busy, tsan |
| 4 | Lock | the same with `with lock:`; only one thread takes it | out/count_lock, half |
| 5 | The price | 2,000,000 additions five ways: sleeps and time | out/times, count_own |
| 6 | Atomic instruction | a lock with a race, then with an exchange; what spinning costs | out/lock_race, lock_spin, atomic, hold |
| 7 | Futex | 0, 1, 2 in six steps, then one wait and one wake in strace; the calls of a real fight, counted without strace; both read 0 without order | out/holdtrace, futex, futex_guest, order |
| 8 | The GIL | the kernel stops a thread, which keeps the GIL (two schedules); four lines in four Pythons; one and two threads at five kinds of work | out/free, count*, cpus, cpus_free |
| 9 | Threads or processes | a crash in one thread; a small table | out/crash |

Tempting wrong ideas: arguments belong to the thread; each thread loses one addition at most; I ran it a hundred times, so it is correct; the lock protects the variable; locks are slow, so I leave this one out; one instruction is always indivisible; Python threads never run in parallel.
Not here: waiting for a condition, deadlock (13); many connections, epoll (14); asyncio and GIL measurements (Python page); the memory model (C++ page).
Next: lesson 13, how threads wait for each other, and why they sometimes wait for ever.
