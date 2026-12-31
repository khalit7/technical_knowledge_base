# Lesson plan: Limits and sandboxes (lesson 18)

Question: how do you run code you do not trust? Slogan: "A view hides, a limit caps, a filter refuses."
Opening: a program written by a model prints the average and tries nine more things; eight work, one is refused although no wall was asked for. Answer in section 6: Docker's own seccomp filter.

| Section | Question | Instance | Wrong idea | Goes to Advanced |
|---|---|---|---|---|
| 1 Three kinds of wall | which harm needs which? | key, memory, owner | one good wall is enough | |
| 2 Capabilities | what may root do? | three containers, three attempts | root without capabilities is harmless | A3 |
| 3 cgroups | how to cap use? | a group by hand; a tree of two; Kubernetes table | "temporarily unavailable" = busy computer | A1, A2, A7 |
| 4 Files | what must it see? | whole folder against box | rights protect my key from a program that runs as me | |
| 5 Network | does it need one? | cards with and without | "temporary failure" is temporary | |
| 6 seccomp | who refused the rare call? | own filter; Docker's list counted; six calls | a filter can refuse a file name | A4, A5 |
| 7 Time limit | is it really gone? | timeout around and inside | "Killed" means over | |
| 8 What is left | is it safe now? | container, gVisor, small machine | second kernel replaces limits | A6 |
| 9 The command | which word stops what? | the program again; 32 runs live | --privileged as a repair | |

Still open at the end: two kernels on one processor (lesson 19). Terms: `terms.json`.
