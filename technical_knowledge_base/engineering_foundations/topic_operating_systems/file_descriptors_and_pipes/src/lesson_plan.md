# Lesson 3, File descriptors and pipes: plan

Question: how do processes pass data to each other? Slogan: a small number that stands for something open. Goes on from lesson 2 (separate memories; the moment between fork and exec).
Puzzle: worker 0 has written its batch and has ended, and the trainer still waits at the pipe. Solved in section 5 (the trainer itself still holds the writing end) and in the summary.

| # | Core idea | Worked instance | Evidence (lesson3/out) |
|---|---|---|---|
| 1 | The file descriptor | two opens give 3 and 4; after a close, 3 comes again | open_two, bad |
| 2 | The open file and its position | trainer and worker 0 read through one position: 0, 6, 12 by hand; a second open has its own | position, rows, rows_right, rows_forkserver |
| 3 | Redirection | `>`, `2>&1` with dup2, both orders | redirect, into_file, redirect_trace, append |
| 4 | The pipe | 65,536 bytes counted; seven batches of 16,384 with a slow trainer; a helper that hangs from 65,537 on | batch, how_full, slow_reader, one_read, helper, capture |
| 5 | The end of a pipe | the puzzle: the trainer's own table; the same program with one close; `yes \| head -1` | no_end, who_holds, with_end, broken |
| 6 | The pipeline | `ls \| wc -l` in 13 lines of Python; every writing end counted before and after exec; without one close it hangs | ls_wc, tables, ls_wc_trace, tee, tee_order |
| 7 | The limit on open files | 1,024 - 3 = 1,021 samples; a leak found by counting | limit, leak, watch, watch_with, raise |
| 8 | Shared memory | 38,535,168 bytes: 588 rounds through a pipe, or none | through_pipe, shared |
| 9 | Passing a descriptor | 6 becomes 5; the way of a real batch, from strace; (workers x prefetch_factor + 1) batches in /dev/shm | pass_on, batch_trace, kept, shm, shm_counts |

Tempting wrong ideas: descriptor 3 is the file; 2>&1 ties 2 to 1 for good; the reader ends when the writer has finished; raise the limit and the leak is gone; a DataLoader sends its batches through a pipe; the disk is full.
Not here: sockets over a network (Protocols course), waiting on many descriptors (14), the page cache (15), how mmap works (9), races on shared memory (12), signals (4: PIPE only named).
Next: lesson 4, what happens on Ctrl-C, or when a cluster stops the job.
