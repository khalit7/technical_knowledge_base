# Lesson 15, Files and the page cache: plan

Opens part 5, "Keeping things". Rebuilt from "Storage and file systems" on 2026-12-31; its former Reading is the Advanced tab.

- **Question**: why is the second epoch so much faster? **Slogan**: the disk is slow, so memory keeps a copy.
- **Needs**: lessons 3 (descriptors, `/proc/PID/fd`, `wchan`) and 9 (faults, the kernel's own frames of a file, `MADV_RANDOM`). **Leaves to lesson 16**: what `fsync` promises, journals, atomic replacement, checkpoints that survive.
- **World**: `data.bin` (10,000 rows, 10,240,000 bytes, 2,500 pages); the small disk (sixteen blocks of 8 bytes; `ckpt` = inode 7, 20 bytes, blocks 4, 9, 5); the practice disk (a virtual machine's disk held to 10,000,000 bytes and 1,000 requests a second, so that every time can be worked out by hand).

| Section | By hand | Counted | Visual |
|---|---|---|---|
| Start | 10,240,000 / 10,000,000 | three epochs: all, 0, 0 bytes from the disk | three bars |
| 1 Inode | byte 10 = byte 74 of the disk | `stat`: 20,000 bytes, 5 blocks | animation, four steps |
| 2 Link | who still leads to the inode | `ln`, `rm`; `df` 78% after `rm`, `lsof +L1` | four moments |
| 3 Page cache | five pages, room for 5 and 4 | 102.4 MB under five limits; 42%, not 12% | grid of ten reads; bars |
| 4 Read-ahead | 4, 8, 16, then 32: 81 requests | 82 and 2,134 requests; larger calls: 40, 10 to 11, 9 to 10 | animation, five steps |
| 5 Dirty pages | marks 85, 128, 171 MB; 400 MB / 10 = 40 s | on the disk after 31 to 34 s; 40 pieces | way of a write; two charts |
| 6 Shards | 10,000 requests and the inodes and names; 9 calls each | 90,492 calls, 10,132 requests | pairs of bars |
| 7 O_DIRECT | multiples of 512 | both epochs from the disk; error 22 | two ways |
| 8 Limits | larger of two quotients; 32 / 54 microseconds | `fio` on the PC's drive | queue; calculator |
