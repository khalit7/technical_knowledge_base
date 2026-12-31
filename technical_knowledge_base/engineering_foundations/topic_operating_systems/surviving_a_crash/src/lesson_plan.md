# Lesson 16, Surviving a crash: the plan (written before the HTML, 31 December 2026)

Question: is the checkpoint safe once `write` returns? Slogan: "Written is not yet kept." Prerequisite: lesson 15. Last lesson of part 5: recap and one combined problem.

Opening: a program writes 1,000,000 bytes and prints "saved"; the power goes 1 s or 8 s later; the file is missing, empty, old or new. Answered at the end of section 6.

| # | core idea | question | worked instance | tempting wrong idea |
|---|---|---|---|---|
| 1 | The three places of a written byte | what does each kind of crash empty? | 1,000 bytes, three calls, three crashes, nine runs | "my program was killed and lost nothing, so the file is safe" |
| 2 | fsync | what does it promise, what does it cost? | 10 MB on the practice disk; a log of 100 lines | "fsync is slow" (it waits for work that was still to do) |
| 3 | Overwriting in place | what does a crash in the middle leave? | small disk, 20 bytes, cut after each step; torch.save killed | "an fsync at the end makes it safe" |
| 4 | Atomic replacement | how is the old or the new always there? | small disk, seven steps; 39 real cuts | "renaming copies the content" |
| 5 | The two fsyncs | what does each one protect from? | each left out, with and without ext4's help | "it worked in my test" |
| 6 | The journal | why is the file system itself whole? | three places change; eight cuts by hand | "the journal protects my data" |
| 7 | A failed fsync | why not simply try again? | a disk that refuses, in the virtual machine | "the second call said yes" |
| 8 | Checkpoints of the job | what does torch.save do, what must I add? | own save, two kept, in the background | "a thread saves what it was given" |

To Advanced: the fsync family with its costs on the ARM laptop, errseq_t, the crash lab, ext4's data modes and jbd2, the root's crash simulator, the traced checkpoint three ways, network and object stores, DCP, the two Debug cases, mistakes and rehearsal.
Still broken at the end: the file was written inside a container; where is it when the container is gone? (lesson 17)
