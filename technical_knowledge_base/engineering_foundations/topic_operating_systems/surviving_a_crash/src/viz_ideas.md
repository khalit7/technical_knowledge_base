# Visualisation ideas: Surviving a crash

What the text needs to be understood: in which of three places the bytes are and which crash empties which; how many different files a cut can leave; which file the name leads to at each step; that notes come before changes; that a second fsync can lie.

## Built (Reading)
| Section | Figure | Kind | Data |
|---|---|---|---|
| opening | four times "saved", four different files | static | `out/crashes.txt` |
| 1 | 1,000 bytes on their way, and what each crash leaves | stepper, plays by itself | `out/crashes.txt` |
| 2 | write puts the work off, fsync waits for it | static bars | `out/cost.txt` |
| 3 | which disks are possible now? 1, 2, 4, 8, 16, 1 | stepper | counted by rule, checked in `check_numbers.py` |
| 4 | name, inode, blocks: ckpt always leads to a whole file | stepper | by hand, the course's small disk |
| 5 | one fsync is missing | static, two cases | by hand |
| 6 | three changes, first noted, then made | stepper | by hand |
| 7 | cache and disk at four moments of a failed fsync | static | `out/failing.txt` |
| 8 | three ways to save step 100 | static, two lanes | `out/background.txt` |

## Kept in Advanced
Hero of the storage layers, fsync/fdatasync/sync_file_range stage, fsync errors before and after, atomic replace stage, crash lab, jbd2 commit stage, crash simulator, traced checkpoint, checkpoint bars, NFS close-to-open.

## Rejected
- A 3D picture of the three places: depth carries nothing.
- A slider for the length of the save against the chance of a loss: the promise gives no chances, only possibilities.
- A picture of drive memory: the virtual machine cannot show it.
