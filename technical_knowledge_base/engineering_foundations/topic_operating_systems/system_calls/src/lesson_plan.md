# Lesson 1, System calls: plan

Question: how does a program ask the kernel for something? Slogan: a program can only compute; for the rest it asks. Opens part 1.
Puzzle: the same 100,000 bytes in one file, one at a time and all at once. First the count (100,000 calls against 1), then the time. Second question: why has the reader never noticed? Solved in sections 6 (the price) and 7 (the buffer), and in the summary.

| # | Core idea | Worked instance | Evidence (lesson1/out) |
|---|---|---|---|
| 1 | Compute or ask | `pass`, ten million additions, one print: 433, 433, 434 calls | alone |
| 2 | User mode and kernel mode | a program with the one instruction `hlt` | halt, guest_halt |
| 3 | The system call | `write(1, "hi\n", 3)` in C beside `os.write`; four registers before and after `syscall` | registers, hel |
| 4 | strace | the one line of `hi.py`, word by word; the same line for C | hi_trace, hi_py_all, hi_c_all, summary |
| 5 | The answer or an error number | `config.yaml` is missing: -2, errno 2, FileNotFoundError; six mistakes on purpose | missing*, errors |
| 6 | The price of a call | function, getppid, 1-byte write; 100,000 bytes in six piece sizes | times, pieces |
| 7 | The buffer | 25 calls as usual; a log killed after 3 s: 0 lines, with -u 30 | puzzle, chunks, lost |
| 8 | A call that waits | `input()` against asking in circles, 3 s each | waiting, ask_trace |
| 9 | What a Python line asks for | eleven lines, counted | lines |

Tempting wrong ideas: my program reads the file; the kernel watches each instruction; root is kernel mode; an error in a trace means something is broken; after a flush the line is on the disk; a program that hangs needs much CPU.
Not here: processes (2), descriptors (3, "a number that stands for something open"), signals and EINTR (4, one sentence), who runs next (5), the page cache and fsync (15, 16).
Next: lesson 2, who starts a process and who notices its end.
