# Lesson 20, The GPU driver: one CUDA call down: plan

Question: what sits between Python and the card? Slogan: the container brings the CUDA runtime; the host brings the driver, `libcuda` included. Wider reading; needs lesson 19.
Puzzle: an image that trains here says "CUDA driver version is insufficient" there; `nvidia-smi` shows CUDA 13.1, installed nowhere (second half solved in section 3, first in sections 3 and 4).
Nothing runs on a card: old recorded runs (machine, driver, date named), NVIDIA's documentation, source of the open kernel modules.

| # | Core idea | Worked instance | Evidence |
|---|---|---|---|
| 1 | The floors; the driver's two halves | the five floors of our PC with versions | `lesson20/out/versions.txt` |
| 2 | ioctl and doorbell | ring of 4 places, put 2 to 3; stepper of 5 | driver source, arXiv 2604.26889; launch.txt |
| 3 | Two versions, two checks: driver new enough (cases 1 to 3), code for the card | our PC: 13.2 on 13.1; four pairs; the 12.6 build on an RTX 5090; checker | NVIDIA's compatibility pages; smi.txt |
| 4 | The GPU container | an ordinary container: lower half there, upper half missing | half.txt; raw/cuda.txt cases 1 and 3 |
| 5 | Sharing one card | two programs of 10 ms: 20, 10, 10 ms | MPS, MIG, GPU Operator documentation |
| 6 | Xid | one wrong address: the program's answer and the log's line | xid.txt, xid_counts.txt; Xid catalogue |
| 7 | State D | sleeper and writer, both sent KILL | stuck1 to 3 (guest, Linux 6.12) |

Tempting wrong ideas: installing CUDA installs the driver; a silent strace is a hang; match nvidia-smi's number; put the driver in the image; a share is a quarter of the card; a CUDA error means a broken card; sudo kill is stronger.
Not here: programming the card (CUDA course), the card itself (Hardware), clusters (ML infra).
Next: lesson 21, the map.
