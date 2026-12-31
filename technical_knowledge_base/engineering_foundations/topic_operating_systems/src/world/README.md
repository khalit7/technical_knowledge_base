# The running world of the operating systems course

Every lesson author reads this first. The plan is [../course.md](../course.md). Quote numbers from `numbers.json` or from a file in `runs/`, never from memory or from an old page.

<!--READY-->
**Everything is ready since 2026-12-30: names and words, the small machine, the job, 44 stages for lessons 0 to 19, five broken jobs for lesson 21, drawings, numbers, checks.** Lesson 20 has no stage (sources only).
<!--/READY-->

## The story
An AI engineer has three programs open on one machine: a **trainer**, an **evaluator** that tests the last checkpoint, and a **notebook** in which he types now and then. Each behaves as if the machine were its own. The course shows how the operating system keeps up that belief, and where it breaks.

The reader meets two things in every lesson:
1. **The small machine**, for paper: one CPU (sometimes two), eight page frames, these three programs.
2. **The real job**: `job/train.py`, 73 lines, a small PyTorch training run with a dataset file, two loader workers, a checkpoint and a clean stop.

The small machine's numbers are ours. Always say which of the two a number belongs to.

## Names
| Name | What it is | Do not write |
|---|---|---|
| trainer | small machine: always computes; real job: the process that runs `train.py` | main process, parent (alone) |
| evaluator | small machine: computes too, less | tester |
| notebook | small machine: computes 1 ms, then waits 5 ms for a key | shell |
| worker 0, worker 1 | the job's two loader processes, children of the trainer | worker (without number), child (alone) |
| thread 1, thread 2 | the two threads of the lost addition | thread A |
| step thread, saver thread | the two threads of the deadlock, inside the trainer; the locks are called `model` and `log` | |
| `data.bin`, `ckpt.pt`, `ckpt.pt.tmp` | the dataset (10,000 rows of 256 numbers of 4 bytes = 10,240,000 bytes = 2,500 pages), the checkpoint, the new one beside it | |
| `ckpt`, `ckpt.tmp` | the same on the small disk (20 bytes in 3 blocks of 8) | |
| the PC, a container, the guest | where a run happened: Linux 6.8; the same kernel 6.8; Linux 6.12 in a virtual machine | "Linux does" without a version |

## Words: one word, one meaning
"Mention" = named once in brackets where the word is defined, then not used.

| Word | Meaning in this course | Lesson | Mention, and collisions with what the reader knows |
|---|---|---|---|
| program | a file with instructions | 0 | never for a running one, except "the three programs" of the small machine (say so in lesson 0) |
| process | a running program with its own memory and its own open things | 0, 2 | task (the kernel's word) |
| thread | one line of execution inside a process; the threads of a process share its memory | 0, 12 | not a GPU thread |
| kernel | the part of the operating system that is always there and may do everything | 0 | **a GPU kernel is something else: say it in lesson 0, then "GPU kernel" only in 20** |
| user mode, kernel mode | what the CPU allows at the moment: little, or everything | 1 | privileged mode, ring 0 and 3 |
| system call | a question to the kernel; "call" for short | 1 | syscall; a function call is always "function call" |
| CPU | one place where one thread can run at a time; this PC has 32 | 0, 5 | "core" only when two CPUs share one (hyper-threading, 7); logical CPU |
| slice | the time a thread may run before the next one gets a turn; 3 ms here | 5 | time slice, quantum; a tensor's slice |
| switch | the CPU stops one thread and goes on with another | 5 | context switch (use it in the title and once); mode switch: say "enters the kernel" |
| voluntary, forced | a switch because the thread waits; because its time was over or another was more urgent | 5 | nonvoluntary (the name in /proc), preempted |
| ready, running, sleeping | could run; runs; waits for something | 5 | runnable; blocked: say "sleeping" |
| waiting time | time spent ready without a CPU | 5 | not the time asleep |
| weight, nice | how large a share; the number that sets it (higher = smaller share) | 6 | a model's weights: "the program's weight" at first use |
| owed time, due | how much less it got than its share; its virtual deadline | 6 | lag, virtual deadline (define both, the source uses them) |
| v, V | a program's CPU time divided by its weight; the average over all, by weight | 6 | virtual runtime |
| limit, stopped | at most so much CPU time per 100 ms; may not run until the next 100 ms | 7 | quota, throttled (the names in cpu.stat) |
| load | not used for "busy": say "how many are ready" | 7 | load average (define once); loading a file |
| address | a number that names one byte, valid only inside its process | 8 | virtual address; place in memory = physical address |
| page | 4,096 bytes of addresses; 100 on the small machine | 8 | **a web page is "this lesson"** |
| frame | 4,096 bytes of real memory; holds one page | 8 | page frame; a video or stack frame |
| page table | per process: which page lies in which frame | 8 | |
| TLB | the CPU's short list of the last pages looked up | 8 | |
| memory | the machine's RAM | 0 | disk space is never memory; GPU memory always in full |
| page fault, fault | the CPU cannot use an address as it stands and asks the kernel; usually harmless | 9 | not an error; segmentation fault: the kernel finds no mapping |
| mapping | a range of addresses that the kernel has promised, of a file or empty | 9 | `map` in Python; VMA |
| first touch, copy-on-write | a frame is given at first use; a shared frame is copied at the first write | 9 | demand paging |
| resident, shared, cached, free | in frames now; used by several processes; copies of file content the kernel may drop; used by nobody | 10 | RSS; **"free" in `free`'s output is not what is available** |
| swap | disk space for pages without a file | 10 | |
| free (a block), give back | tell the allocator that you need it no more; tell the kernel | 11 | the two are different: that is the lesson |
| allocator, heap, hole | the library that hands out pieces; its memory; a free piece between used ones | 11 | the caching allocator of a GPU; a heap as a data structure |
| lock | only one thread at a time may hold it | 12 | mutex; a database lock |
| race | the result depends on who is first | 12 | data race |
| lost addition | the course's race: one of two additions vanishes | 12 | lost update |
| GIL | Python's global lock: one thread at a time runs Python code | 12 | |
| deadlock | each waits for what another holds, for ever | 13 | |
| condition variable | sleep until another thread says that something may have changed | 13 | |
| descriptor | the small number by which a process names something it has open | 3 | file descriptor (use it in the title and at first), fd, handle |
| pipe | a one-way channel in the kernel: bytes in at one end, out at the other | 3 | `\|` in a shell makes one |
| signal | a mark on a process that makes it stop what it does and react | 4 | interrupt |
| exit code | the number a process leaves behind; 128 + signal number in a shell | 2, 4 | return code |
| zombie, orphan | ended but not asked for; its parent ended first | 2 | |
| ready (a connection) | a read would not have to sleep | 14 | the same word as in lesson 5: say "ready to run" there and "ready to read" here |
| event loop | one thread that asks which are ready and serves them in turn | 14 | |
| block | the piece in which a file system hands out the disk: 4,096 bytes; 8 on the small disk | 15 | **a transformer block**; "to block" is never used: say "sleep" or "wait" |
| inode | the file itself: its size and where its blocks are; the name lies in a folder and points to it | 15 | |
| folder | a file that lists names and inode numbers | 15 | directory |
| page cache | file content kept in frames | 15 | KV cache, a GPU's cache |
| cold, warm | not in the page cache, in it | 15 | |
| written, kept | handed to the kernel; on the disk | 16 | flushed, durable |
| namespace | a private view of one kind of thing (process numbers, mounts, network, ...) | 17 | a Python namespace |
| cgroup | a group of processes with common limits and counters | 7, 17, 18 | |
| container | processes with private views and limits, on the same kernel | 17 | not a small virtual machine |
| image, layer | the files a container starts from; one of the stacked sets of changes | 17 | a picture; a network's layer |
| filter | a list of the system calls that a process may make | 18 | seccomp |
| host, guest | the machine and its kernel; the virtual machine and its own kernel | 19 | |
| hypervisor | the program that runs guests; here Linux's KVM with QEMU | 19 | |
| exit (of a guest) | the guest does something that the host must do for it: always "a VM exit" | 19 | the exit of a process |

Units: 1 KB = 1,000 bytes, 1 MB = 1,000,000. `/proc` and `ps` print "kB" and mean 1,024 bytes: say so once.

## By hand: the small machine
`python3 small_machine.py` prints every table with all intermediate values, `python3 small_machine.py 5` those of lesson 5. `check_world.py` works them out a second way.

- **Lesson 2.** A loop that forks twice: 3 processes if the child leaves the loop, 4 if it goes on. Three forks in a row: 8.
- **Lesson 5.** On the CPU: trainer 13 ms, evaluator 7, notebook 1 + 1 + 1 with 5 ms asleep after the first and the second; all start at 0 in this order. Rules: whoever wakes or loses the CPU goes to the end of the queue; if both happen in the same ms, the woken one is first; a slice that ends with nobody waiting simply goes on. A switch costs nothing here (say so).

| | trainer ends, waited | evaluator | notebook (longest single wait) | switches | CPU idle | all done |
|---|---|---|---|---|---|---|
| first come first served | 13, 0 | 20, 13 | 33, 20 (20) | 2 | 10 | 33 |
| slices of 3 ms | 22, 9 | 18, 11 | 23, 10 (6) | 9, of these 5 forced | 0 | 23 |
| slices of 3 ms, two CPUs | 13, 0 | 8, 1 | 16, 3 (3) | 4, all CPUs together | 9 | 16 |

  Slices, ms by ms: `TTT EEE N TTT EEE TTT N E TTT T N`. On two CPUs the trainer moves from CPU 0 to CPU 1 at 3 ms.
- **Lesson 6.** Weights 7, 2, 1; a request is 14 ms (chosen so that everything divides: v grows by 2, 7, 14). v = CPU time / weight; V = (7 v1 + 2 v2 + 1 v3) / 10, so V grows by 1.4 per slice; owed = weight x (V - v), adds up to 0; due = v + 14 / weight. EEVDF runs, among those that are owed something or nothing (v <= V), the earliest due.
  - EEVDF: T E T T N T T E T T. Smallest v first (the idea of the older scheduler, up to 6.5): T E N T T T E T T T. Both give 98, 28, 14 ms of 140; the trainer's longest wait is 14 ms against 28.
  - The rule "owed" decides at 14 ms: the trainer is due first (4) but has had 4.2 ms too much, so the evaluator (due 7) runs.
  - The notebook wakes at 42 ms: placed at v = V = 4.67 with nothing owed, due 18.67; with its small weight it first runs at 112 ms. A small weight means a small share and also a late turn.
  - Left out (say so): 6.8 keeps the owed time over a sleep and enlarges it on return (PLACE_LAG), gives a new thread half a request (PLACE_DEADLINE_INITIAL), checks on ticks of 1 ms, and a woken thread can interrupt. Definitions: `kernel/sched/fair.c` v6.8, avg_vruntime, entity_eligible, update_deadline, pick_eevdf.
- **Lesson 7.** A limit of 2 CPUs = 200 ms of CPU time per 100 ms. 8 threads of 40 ms: 25 ms run, 75 ms stopped, 15 ms run: 115 ms. 2 threads of 160 ms, the same 320 ms of work: 160 ms. 8 threads of 24 ms: 24 ms, never stopped. Ten times the work: 1,525 against 1,600 ms. **Do not teach "more threads are slower" from this table**: on paper the limit only makes the work jerky. What makes 16 threads slower in the real run is that waiting threads burn the budget (CPU time 25 s instead of 6 s).
- **Lesson 8.** Pages of 100 bytes, frames 0 to 7. Trainer: page 0 in frame 5, 1 in 6, 2 in 4. Evaluator: 0 in 3, 1 in 0. Notebook: 0 in 1, 1 in 7. Frame 2 is free. Address 134 leads to 634, 34, 734. TLB with two places, 12 reads of pages 1, 2, 3: page after page 3 look-ups, from page to page 12.
- **Lesson 9, 10.** The trainer touches address 320 (page 3) for the first time: frame 2, so 220; no frame is free. The evaluator wants address 250 (page 2), the ninth page: the longest unused page with a copy on the disk is the notebook's page 0 (program text) in frame 1: dropped, 250 leads to 150, nothing written. If only pages without a copy were left and there is swap: the notebook's page 1 is written out first, frame 7, 750. Neither: the trainer is killed (most pages), 4 frames come back.
- **Lesson 9, fork.** The trainer, alone, pages in 5, 6, 4, 2, forks worker 0: 4 frames in use. Worker 0 writes 134: copy in frame 0 (5 in use). The trainer writes 134: it is the only owner now, no copy (5). The trainer writes 334: copy in frame 1 (6). Worker 0 writes 334: no copy (6). 4 faults, 2 copies, pages 0 and 2 still shared; a full copy would need 8.
- **Lesson 11.** Heap of 28 units: weights 8, batch 5, metrics 6, grads 4, names 2, 3 free at the end. Free batch and grads: holes 5, 4, 3 = 12 free, largest 5, a request of 7 does not fit. Free metrics too: 5 + 6 + 4 = 15 in one piece. A request of 3: first fit takes the hole of 5, best fit the one of 3. With only names (units 23 and 24) left and pages of 4 units, 2 of 7 pages are still needed (it lies across a border), 5 are empty, none of them at the end: a heap that only shrinks from its end gives back nothing.
- **Lesson 12.** Counter 20, thread 1 adds 8, thread 2 adds 5, right: 33. Of 20 orders of read, add, write, 2 give 33, 9 give 28, 9 give 25.
- **Lesson 13.** Two locks: of the 6 ways to go when the orders are opposite, 2 end stuck; with the same order 2 ways, none stuck (ways, not probabilities). Queue of two places, 3 ms to make a batch, 7 ms to use it, 7 batches: put at 3, 6, 9, 12, 17, 24, 31; taken at 3, 10, 17, ... 45; done at 52; the worker sleeps 10 ms, the trainer 3.
- **Lesson 14.** Five connections, 4 messages at 3 different moments in 16 ms: asking each every ms 80 questions, "which are ready?" 3.
- **Lesson 15.** Five blocks read twice: room for 5 pages 5 + 0 disk reads; room for 4 (longest unused goes) 5 + 5.
- **Lesson 16.** `ckpt` is inode 7, 20 bytes in blocks 4, 9, 5; the new one inode 8, blocks 11, 3, 14. Power cut, with the strict rule that anything not forced may be lost in any combination: in place, `ckpt` can be broken after every step from the opening on; beside with fsync, never; without the fsync, broken after the rename in 14 of 32 combinations. Only the program killed: in place 0, 8, 16 bytes, then complete; beside always whole.
- **Lesson 17.** Layers from the top: your change (train.py v2, notes.txt removed), torch (torch, notes.txt), Debian (python3, train.py v1, sh). Numbers outside and inside: trainer 4120 and 1, worker 0 4131 and 7, worker 1 4132 and 8.
- **Lesson 19.** The guest's frames 5, 6, 4 lie in the host's 9, 2, 7: the trainer's address 134 is 634 in the guest and 234 in the host. Table reads per address: 4; in a guest (4 + 1) x (4 + 1) - 1 = 24.

## Stages
`bash stages/run.sh s05_switches` runs one in its place and keeps the output in `runs/` (`KEEP=0`: only show; `NAME=os-l05`: your containers' name). The place stands in the stage's line `RUN:`. The shown command `box` or `guest` is the lab's script: on a page show the plain command and say where it ran.

| Lesson | Stage | Place | The count that carries it |
|---|---|---|---|
| 0 | s00_three_programs | box | same address, three values; CPU time 1.50 + 1.50 + 0.00 s of 3 s |
| 0 | s00_job | box | 2 workers; 150 steps ask the kernel about 79,000 times, 27,231 of them before the first line; 1,290 files opened |
| 1 | s01_print (+ s01_hello.c) | box | one print = 1 write of 442 calls; C 31 calls; 1,000 prints into a file = 1 write |
| 1 | s01_read | box | 100,000 bytes: 100,001, 26 or 1 read calls |
| 2 | s02_fork_wait, s02_fork_wait_c | box | the same process number before and after exec; exit code 3 |
| 2 | s02_two_forks, s02_zombie_orphan | box | 3 or 4 processes; state Z, no memory, kill does nothing; the orphan's parent becomes 1 |
| 3 | s03_pipe, s03_no_end, s03_pass_fd | box | 16 bytes; a pipe holds 65,536; no end while the trainer itself holds the writing end; number 8 becomes 5, one position |
| 4 | s04_stop_the_job, s04_signals_do_not_queue | box | exit codes 0, 130, 137, checkpoint only with TERM; 3 signals sent, 1 arrives |
| 4 | s04_number_one | box, stopped from outside | 137 without a handler or under a shell, 143 with --init, the handler's own code with a handler |
| 5 | s05_switches | box, 1 CPU | two busy: 339 and 333 forced in 2 s, about one per 3 ms; a sleeper: 200 voluntary, 0 forced |
| 6 | s06_nice_shares | box, 1 CPU | nice 0, 5, 10: 69.7, 22.9, 7.5% (from the weights 69.7, 22.8, 7.5) |
| 7 | s07_which_cpus, s07_limit | box, limit 2 | 32 seen, 16 taken by PyTorch, 2 allowed; stopped in 8 of 32 periods with 2 threads, 127 of 127 with 16 (another run: 5 of 23 and 66 of 66; the PC was busier in the kept one) |
| 7 | s07_starving_loader | box | the trainer waits 76, 69, 40, 7, 2% with 0, 1, 2, 4, 6 workers |
| 8 | s08_same_address | guest | same address, frame changes at the write |
| 8 | s08_tlb (+ .sh) | guest | 100 million reads: page table read about 900 times (16 pages), 99 million (131,072 pages), 3,200 (the same in huge pages) |
| 9 | s09_first_touch, s09_mapped_file, s09_copy_on_write | box | 0, 2,500, 0, 7,500 faults, 21 with huge pages; 158 faults for 2,500 mapped pages, no read; 42 faults to read, 2,501 to write; a Python list is copied by reading it (3,922) |
| 10 | s10_killed, s10_kinds | box 300m, 600m | -9 = 137, empty error text, oom_kill 1; resident adds up to 624 MB, really 267; file copies give way |
| 11 | s11_freed (+ .sh), s11_tensors | box | all freed +1 MB; one block kept: +102 MB; 100,000 small tensors deleted: +136 MB, after malloc_trim +2 |
| 12 | s12_shared_or_not, s12_race, s12_price | box | 11 to 12 of 20 million additions arrive; exact with a lock or atomic; rough 4, 9, 53 ns for atomic, lock, system call; no futex call without a rival |
| 12 | s12_lost (+ _run.sh) | plain | Python 3.14: `counter += 1` exact with the GIL, about half lost without it; with a call in between it loses in both |
| 13 | s13_queue, s13_deadlock, s13_fork_with_lock | box | 3 and 1 sleeps against millions of looks; state S, futex, CPU time stands still, the two lines; 1 thread in the forked worker |
| 14 | s14_connections | guest | 1 thread, +2 MB against 5,001 threads, +82 MB and 80 MB of kernel stacks |
| 15 | s15_cold_warm, s15_names | guest, box | from the disk 10,240,000, 0, 0, 10,240,000 bytes; written: 0 on the disk before fsync; names 2, inode 1 |
| 16 | s16_power_cut (+ s16_save.py; about 3 min) | guest, power cut | after 0.2 s: the old one until the fsync, then the new one (in place too: luck); 3 s later: in place 0 bytes left; without the fsync and without ext4's help 0 bytes; beside always whole |
| 17 | s17_layers, s17_by_hand | guest | process number 1, one process seen (94 outside), the image unchanged |
| 18 | s18_walls (+ s18_untrusted.py) | guest | worked: 7, 6, 5, 4, 3, 2, 1, 0 of seven tries, one wall each |
| 19 | s19_three_kernels, s19_tiny_vm | all, guest | 6.8.0, 6.8.0, 6.12.123; 100,000 additions without an exit, 3 letters and a halt = 4 |
| 21 | b1_slow (part 2), b2_killed (3), b3_stuck (4), b4_half_a_checkpoint (5), b5_small_shm (6) | box | each run wrong, then cured; the head names the cause and what tells |

### What a lesson author must know
- One run is kept for each stage; counts of threads and locks (s00_job's futex calls, s05's last case, s12, s14) move a little from run to run. Quote the kept run.
- Times called rough are single runs, except s12_price (middle of 21 repeats, three starts; the PC was busy, load 14). None carries a claim.
- **torch.get_num_threads() is 16, not 32, on this PC**; it follows the CPUs it may be put on, not the limit.
- **s05:** one forced switch about every 3 ms fits the base slice of this kernel (inventory B read 2.8 ms). The two that wait for each other are counted partly as forced: a woken thread interrupts the one that woke it. Not needed in the main line.
- **s08_tlb:** perf's count "dTLB-load-misses" on this AMD CPU inside a virtual machine; use only its order of size. This PC's CPU shows no PCID, so Linux empties the TLB at a switch between processes (inventory C, VM-1).
- **s09:** huge pages only when asked for (`madvise`) on the PC; in the guest they are always on. NumPy asks for them for arrays of 4 MB or more, so a NumPy array makes far fewer faults than its pages.
- **s11:** one big tensor does give its memory back; only many small ones do not. jemalloc without its background thread gives nothing back while the program sleeps. That a deleted list of tensors keeps +136 MB fits one small block left near the end of the heap; which block was not looked up.
- **s12:** `counter += 1` loses nothing with the GIL in Python 3.13 and 3.14: use the form with a call. In C the counter is `volatile`; without it gcc would write once at the end.
- **s13_fork_with_lock:** true for `fork`, the default of Python 3.13; from 3.14 the default on Linux is forkserver.
- **s16:** the disk of the guest is a file on the PC. The runs show the loss of the page cache only, not of a drive's own cache. ext4 repairs the commonest mistake by itself (auto_da_alloc): the text shows both.
- **s17, s18** need root over a kernel: only in the guest. A reader can try the same with Docker's flags. In s18 the filter is a short list of refused calls, to keep it readable; Docker's is a list of allowed ones, which is safer.
- **b5:** PyTorch 2.16 now says "No space left on device" with a clear error; the "Bus error" of older versions did not appear.
- s04_stop_the_job sends the signal to the trainer only. Ctrl-C in a terminal reaches the workers too.

## The job
`python train.py [steps] [workers] [folder]`; the dataset first: `python make_data.py /tmp/job/data.bin`. In the box: `~/kb_data/os/lab/box -d <this folder>/job -- sh -c 'mkdir /tmp/job; python3 make_data.py /tmp/job/data.bin; python3 train.py 300'`. 157 batches of 64 are one epoch; every epoch starts two new workers. The old, longer job in `../trace/job` belongs to the old tracer: never mix their numbers.

## Drawings
Paste `world_draw.js` into the page (global `OSW`), then `OSW.draw(element, kind, options)`: it draws once at the element's width; draw again when the width changes (last script of `build_demo.py`). Every function also returns a string without a browser, so a root's make_static script can call `OSW.strip({lesson, href})` and `OSW.courseMap({lesson, href, time})`; `OSW.place(n)` gives "Part 2, Sharing the processor: lesson 5 of 21".

| Kind | Shows | Lessons |
|---|---|---|
| `cpus` | who has which CPU when, by CPU or by program (`by`), with switches; `upTo` for a stepper | 5, 6, 7 |
| `processes` | parent, children, state, open descriptors, a pipe | 2, 3, 4 |
| `crossing` | program and kernel, the call down and the answer up | 1, 3, 15 |
| `pages` | up to three page tables over eight frames; shared, copied, one address followed | 8, 9, 10, 19 |
| `membar` | kinds of memory on one scale, with a limit | 10, 11 |
| `threads` | two threads step by step over one value or two locks; `upTo` | 12, 13 |
| `fileway` | program, page cache, disk, with a power cut | 15, 16 |
| `walls` | nested walls and what each stops | 17, 18, 19 |

Options stand above each function; `demo.html` (from `build_demo.py`) shows one of each. Colours: trainer blue, evaluator green, notebook orange, worker 0 yellow, worker 1 teal, kernel and shared purple. The orange of the notebook is close to the colour for "wrong": never let colour alone say "wrong". `gen_course.py` copies parts and lessons from `../course.md`; `node check_draw.mjs <folder outside the repository>` checks widths, label sizes, overlaps in both themes.

## Files
`small_machine.py`, `check_world.py`, `build_numbers.py`, `numbers.json`; `job/`; `stages/` with `run.sh`; `runs/` (text only); `world_draw.js`, `gen_course.py`, `build_demo.py`, `demo.html`, `check_draw.mjs`. Outside the repository: `~/kb_data/os/world/py` (Python 3.14, free-threaded). After a change: `bash stages/run.sh <name>`, `python3 build_numbers.py`, `python3 check_world.py`.
