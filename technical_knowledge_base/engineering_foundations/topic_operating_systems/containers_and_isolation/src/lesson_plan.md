# Lesson 17, Containers: namespaces and images: plan

Question: what is a container, really? Slogan: a process with a private view.
Puzzle: the same process is number 1 of 3 inside and an ordinary number among hundreds outside (solved in section 2).

| # | Core idea | Worked instance | Evidence (lesson17/out) |
|---|---|---|---|
| 1 | Container: ordinary processes, one kernel | uname inside and outside | kernel, logs, outside |
| 2 | Namespace; two numbers of one process | four questions to two lists; stepper of 5 | both, kill, ns |
| 3 | The other views | ten questions on the PC and inside; port 8000 twice; files of user 0 | inside, pc, nskinds, ports, owner |
| 4 | A container by hand | ten lines of Python; stepper of 6 | steps, steps_end, by_hand, first_child, rootless (virtual machine) |
| 5 | Image and layers | three tiny folders under one overlay; stepper of 5 | layers, truncate (virtual machine), history |
| 6 | Writable layer and volume | a result that is lost, and one that stays; one byte costs 483 MB | diff, gone, volume, again, hidden, shm, big |
| 7 | Build cache | two orders of one Dockerfile; live switch | build_good, build_bad, history, fat |
| 8 | docker run | the chain; parent of our process; the calls of runc | parent, runc (virtual machine) |
| 9 | What a view does not do | no limits, user 0, one kernel; container against virtual machine | nolimit, user, inside, rights |

Tempting wrong ideas: a container is a small machine; one of the two numbers is false; root inside is harmless; what a job writes is in the image; deleting makes an image smaller; a container is a safe box.
Not here: number 1 and signals (4); limits, capabilities, filters, sandboxes (18); virtual machines (19); GPUs in containers (20).
Next: lesson 18, limits and sandboxes.
