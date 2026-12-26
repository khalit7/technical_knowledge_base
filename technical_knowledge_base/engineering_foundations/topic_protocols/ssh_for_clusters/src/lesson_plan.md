# Lesson plan: lesson 21, SSH for clusters

Prerequisite: lesson 20 (5 in a clause). Slogan: "One login, many channels." Next: lesson 22, the map.

**Puzzle.** A notebook listens at 127.0.0.1 of the cluster machine. In the browser at home, http://127.0.0.1:8888 shows it. Whose 127.0.0.1 is this? Solved in section 2.

| Section | One idea | Shown with |
|---|---|---|
| 1 | Channel: a login is dear, one more conversation costs two trips | by hand with -M and -S, the packets; how connection, channel and window belong together; ten commands, what ends with the login |
| 2 | Tunnel: the first number is mine, the rest is read at the other end | the run, animation, the notebook's log, a third machine; the life of a tunnel: it starts without looking, belongs to a login, `-O cancel` |
| 3 | "Reset" through a tunnel: nobody listens over there | three causes with the same messages; the reason needs a window (`ControlPath=none`); the port that is taken, `-L` with four parts |
| 4 | 127.0.0.1 is shared by everybody on the machine | Ben asks, in three settings; a socket in an aside |
| 5 | -R and -D | one use each; live box with 32 runs |
| 6 | Copying: count the trips per file | 100 files against one; tar and rsync; a copy cut in the middle |
| 7 | tmux: a program that is no child of the channel | the training killed and not killed; quiet connections |
| 8 | One configuration, six commands | the morning, what is left after a break; certificates in five sentences with a link |

Boundary: one login step by step is lesson 20; certificates, limits and Slurm are in its Advanced tab; Slurm and training are other courses.
