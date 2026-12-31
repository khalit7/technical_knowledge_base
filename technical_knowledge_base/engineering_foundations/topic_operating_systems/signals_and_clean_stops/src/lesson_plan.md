# Lesson 4, Signals and a clean stop: plan

Question: what happens on Ctrl-C, or when a cluster stops your job? Slogan: a signal is a tap on the shoulder, except for KILL.
Puzzle: the same job stopped by TERM saves its checkpoint, by KILL it does not (solved in sections 3 and 5); and in a container the polite signal seems to do nothing for ten seconds (section 7).

| # | Core idea | Worked instance | Evidence (lesson4/out) |
|---|---|---|---|
| 1 | Signal and default action | five signals to a program that has prepared nothing | defaults |
| 2 | Sent, pending, delivered | TERM to a paused process; stepper of 5; three signals become one | pending, paused, taps20 |
| 3 | Handler, only a flag | a model saved in the middle of a step; stepper of 6 | halves |
| 4 | Python runs it later | one long calculation in C; 60 delays in three situations | busy, busy_default, late, thread_handler |
| 5 | KILL and STOP | the kernel refuses a handler | kill_handler, slow_kill (virtual machine) |
| 6 | Clean stop, grace period | step 8 s + saving 5 s against 10 s and 20 s; live sum | grace |
| 7 | Number 1 in a container | five starts, stopped three times each; live figure | number_one |
| 8 | Process group | the family of three; Ctrl-C on the job; torchrun; after KILL | family_*, job_*, ctrl_c20, inherit, both_ctrl_c, torchrun, left, nohup, second_tap |
| 9 | Reading the ending | five endings asked by a shell and by Python | codes, hidden |

Then: summary with two decision tables, recap of part 1, one combined problem (problem), interview.
Tempting wrong ideas: kill kills; polite means time to save; the handler should save; docker is slow; --init cures it; 137 means memory.
Not here: a checkpoint that survives a crash (16); the memory kill (10); namespaces (17); Slurm and Kubernetes themselves (ML infra).
Next: lesson 5, who runs next.
