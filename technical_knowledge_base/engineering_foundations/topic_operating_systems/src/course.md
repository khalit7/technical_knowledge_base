# Operating systems: course plan

Approved by Khalid on 2026-12-30. Level: from zero, for an AI engineer who uses Linux every day but never studied operating systems. Goals: build it, know the internals, judge and debug, answer interview questions. Evidence: this Linux PC, on the CPU, with Docker. Old pages are reused, restructured, retitled or split; nothing true is lost (ledger).

**Spine:** every program behaves as if it had the machine to itself. The operating system keeps up that belief while many programs share one processor, one memory and one disk; most strange failures are places where the sharing shows through.
**World:** two things, used in every lesson.
- **The small machine**: one or two CPUs, eight page frames and three programs, small enough to work through by hand.
- **The real job**: the small PyTorch training job already in `trace/JOB.md` (dataset file, two loader workers, training steps, checkpoint, clean stop), run on this PC.

| # | Page (folder) | The question it answers | World stage | Slogan | Path |
|---|---|---|---|---|---|
| **Part 1** | **Programs and the kernel** | What is a running program, and who does it ask for things? | | | |
| 0 | Topic: operating-systems (root, rebuilt) | What does an operating system do for you? | three programs, one machine; the job from start to exit | "Everyone believes they are alone." | core |
| 1 | System calls (new: system_calls) | How does a program ask the kernel for something? | one print, then one file read, traced | "A program can only compute; for the rest it asks." | core |
| 2 | Processes: fork, exec, wait (processes_and_syscalls, rebuilt; retitled) | Where do processes come from, and where do they go? | the job starts its two workers | "Copy yourself, then become something else." | core |
| 3 | File descriptors and pipes (new: file_descriptors_and_pipes) | How do processes pass data to each other? | a batch travels from a worker to the trainer | "A small number that stands for something open." | core |
| 4 | Signals and a clean stop (new: signals_and_clean_stops) | What happens on Ctrl-C, or when a cluster stops your job? | the job told to stop in the middle of a step | "A signal is a tap on the shoulder, except for KILL." | core |
| **Part 2** | **Sharing the processor** | Who runs next, and for how long? | | | |
| 5 | Scheduling and context switches (scheduling_and_cpu_time, rebuilt; retitled) | How do many threads share a few CPUs? | three programs on one CPU, by hand | "Run a little, stop, let the next one in." | core |
| 6 | Linux's fair scheduler (new: the_fair_scheduler) | How does Linux decide what is fair? | the same three programs under EEVDF | "Whoever is owed time, and is due first." | wider |
| 7 | The CPU budget of a job (new: cpu_budget_of_a_job) | Why is the job slow when the CPUs look free? | too many threads, a CPU limit, a loader that starves the trainer | "Count the CPUs you may use, not the ones you see." | core |
| **Part 3** | **Sharing the memory** | How can every program have all of it? | | | |
| 8 | Virtual memory: pages and the TLB (virtual_memory, rebuilt; retitled) | How can two programs use the same address? | eight frames, three page tables, by hand | "Every address is looked up." | core |
| 9 | Page faults, mmap and copy-on-write (new: page_faults_mmap_and_copy_on_write) | When does memory really get used? | the dataset mapped; the workers forked | "Promise now, pay on first touch." | core |
| 10 | Out of memory (new: out_of_memory) | Who used it all, and why was my job the one killed? | the job under a memory limit, until it is killed | "Free memory is not what 'free' says." | core |
| 11 | Memory allocators (memory_allocators, rebuilt; retitled) | You freed it: why did the process not shrink? | tensors made and freed; the holes they leave | "Freed is not the same as given back." | core |
| **Part 4** | **Doing things at once** | What goes wrong when threads share, and how do you wait well? | | | |
| 12 | Threads, races and locks (concurrency, rebuilt; retitled) | Why is the counter wrong? | two threads, one step counter; then the GIL | "Read, add, write: three chances to be interrupted." | core |
| 13 | Waiting and deadlock (new: waiting_and_deadlock) | How do threads wait for each other, and why do they sometimes wait for ever? | the prefetch queue; a fork that copies a held lock | "Sleep until you are woken, look again, and always take locks in one order." | core |
| 14 | One thread, thousands of waits (new: event_driven_io) | How does one thread serve 10,000 connections? | a small log collector for many jobs | "Do not wait for one; ask which are ready." | core |
| **Part 5** | **Keeping things** | What is a file, and when is it safe? | | | |
| 15 | Files and the page cache (storage_and_file_systems, rebuilt; retitled) | Why is the second epoch so much faster? | the dataset read cold, then warm | "The disk is slow, so memory keeps a copy." | core |
| 16 | Surviving a crash (new: surviving_a_crash) | Is the checkpoint safe once `write` returns? | the power cut in the middle of a checkpoint | "Written is not yet kept." | core |
| **Part 6** | **Walls between programs** | How do you box in a program, or a whole system? | | | |
| 17 | Containers: namespaces and images (containers_and_isolation, rebuilt; retitled) | What is a container, really? | the job boxed by hand, then by Docker | "A process with a private view." | core |
| 18 | Limits and sandboxes (new: limits_and_sandboxes) | How do you run code you do not trust? | code written by an AI model, boxed one wall at a time | "A view hides, a limit caps, a filter refuses." | core |
| 19 | Virtual machines (virtualization_and_gpu_driver_stack, rebuilt; retitled) | How can a whole kernel run as a guest? | a second kernel booted on this PC | "A container shares the kernel; a virtual machine brings its own." | core |
| 20 | The GPU driver: one CUDA call down (new: the_gpu_driver_stack) | What sits between Python and the card? | one call, followed from Python to the card | "The container brings the CUDA runtime; the host brings the driver, libcuda included." | wider |
| 21 | Operating systems: the map (new: the_map_of_operating_systems, read last) | Something is wrong: where do you look? | five broken jobs; from a symptom to its cause | "Name what is shared, then ask who is waiting for it." | core |

22 lessons: 20 core, 2 wider (6 and 20). No core lesson needs a wider one.

## What every lesson does
- The header names its part and place. The first lesson of a part opens with what the part is for; the last closes with its recap and one skippable combined problem.
- Opens with a puzzle from the job; one core idea per section, a heading by its standard name, defined first; the small machine by hand before the real one; short Python or C he can run, with its real output; "In a real system" boxes for training and LLM work; interview questions, closed; a summary for later.
- C is never assumed: the first C in a lesson is explained line by line beside the same thing in Python.
- Reading at most 35 minutes. Old dense material goes to the Advanced tab, whole, with its ids.
- The front page's simulators, call tracer and 27 broken jobs move to the lessons that teach them, once each.

## Evidence
- This PC: Linux 6.8 (its scheduler is EEVDF), 32 CPUs, 60 GB of memory, NVMe disk with ext4. The old numbers came from Linux 5.10 in a virtual machine on a Mac: run again here, or kept in Advanced with their machine named.
- **Counts before clocks**: calls, faults, switches, bytes. Another session shares this PC; a time is a median of repeats, marked "rough", and never decides what a count can.
- A failure is shown by making it happen, always inside a container or a guest with its own memory and CPU limits, never on the PC itself. Power cuts, kernel settings and anything needing root happen only in a guest virtual machine. The PC is never made to run out of memory, and its page cache is never dropped.
- No GPU: lesson 20 uses sources and the material already here, and says so. One memory node only, so NUMA is taught from sources.
- Disk is 93% full (130 GB left): this course stays under 20 GB.

## Boundaries
- **PyTorch**: DataLoader use, pinned memory in the loop. **CUDA**: streams, kernels. **Hardware**: caches, memory and disk latency. **Databases**: write-ahead log, transactions, database locks. **Protocols**: sockets and TCP. **Programming languages**: asyncio, the GIL in Python code, C++ atomics. **ML infra**: Slurm, Kubernetes, network storage. Each is used in a clause and linked.
- **AI agents** (the other session's, never edit) owns an agent's permissions; lesson 18 owns the walls underneath.

## Prerequisites (pages.json)
0: none. 1 to 3: the lesson before. 4: lesson 2. 5: lesson 2. 6: lesson 5. 7: lesson 5. 8: lesson 2. 9: lesson 8. 10: lesson 9. 11: lesson 9. 12: lesson 5. 13: lesson 12. 14: lessons 3 and 12. 15: lessons 3 and 9. 16: lesson 15. 17: lesson 4. 18: lessons 7, 10 and 17. 19: lessons 8 and 17. 20: lesson 19. 21: lessons 11, 13, 14, 16, 18 and 19.

## Order of work
World and inventories first; then lesson 0; lessons 1, 5, 8 and 12 open their parts; the rest as their prerequisites pass. Up to seven agents at a time, no more than three measuring at once.
