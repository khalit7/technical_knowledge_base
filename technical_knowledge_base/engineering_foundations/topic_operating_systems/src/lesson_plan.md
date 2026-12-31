# Lesson 0 (Topic: operating-systems, the course root): the plan

2026-12-30. Course plan: `course.md` (row 0); world: `world/README.md` (names, words, the job, the drawings). Numbers: `lesson0/out/` (`lesson0/run_all.sh`), put on the page by `lesson0/make_static.mjs`.

## Opening
First page of the subject; needs Python and a terminal. Puzzle: two running copies of one program, one CPU: the same address holds 11 and 22, and in 3 s each computed for 1.50 s. Slogan (section 4, when the puzzle is solved): everyone believes they are alone.
Core ideas (6): operating system, kernel, sharing time, private addresses, files, walls.

## Sections (question; instance; what is stated)
1. **Operating system**: three ordinary bugs on an imagined bare machine; the same bugs today (segmentation fault, permission denied).
2. **Kernel**: three floors, seven steps: computing needs no question, reading a file does, a refusal. User and kernel mode in a clause; system call.
3. **Sharing time**: 1.50 + 1.50 = 3.00; about 500 stops, so slices of about 3 ms; who waits sleeps. Second half of the puzzle.
4. **Private addresses**: one list per process; two hotels. First half of the puzzle.
5. **Files**: written, read back, power cut, one file empty and one kept.
6. **Walls**: process, user, container (same kernel version), virtual machine (another).
7. **The job from start to exit**: five parts, time against calls.
8. **Killed, slow, stuck, lost**: what you see, what you may think, what it can be, which lesson.
Then summary, four interview questions, course map.

## Decisions
- The two copies are made by `fork` (as in the world's stage s00): two separate starts get different addresses, because Linux chooses them partly at random. A closed box in section 4 shows it.
- Time comes before addresses, although the puzzle names the addresses first: it is the easier half, and it needs the timer of section 2.
- The real job's 150 steps are cut into five parts at lines that the job prints, so times (21 runs) and counts (one traced run) have the same borders.
- Not in the main line: how a call works (1), who runs next (5), pages (8), exit codes (4), threads (12).

## Advanced tab
The old Reading tab, whole, with its ids and section numbers. OS simulators, Syscall tracer and Debug lab stay until their lessons take them.
