# Visualisation ideas: Storage and file systems

(Since 2026-12-31 the visuals on fsync, atomic replacement, journaling, NFS and checkpoints are in lesson 16, `surviving_a_crash`.)

What the text needs to be understood: where data is at each moment (program, page cache, device cache, media); how the kernel turns small reads into few requests; when dirty data leaves memory; what each durability call actually does; what a crash leaves behind for each write protocol; what checkpoints cost.

Scores: teaching value (1 to 5) x data reality (1 to 3), minus clutter.

## Built
| Idea | Score | Placement | Data | Why it earns its place |
|---|---|---|---|---|
| Crash lab: seven checkpoint protocols, every crash point, two persistence models (POSIX only, ext4 as configured), grid of all points | 5 x 3 | own tab | call sequences from strace of the real job's checkpoint (`raw/ckpt_trace.txt`); rules from man pages and ext4 source | The question "what does a crash leave?" has a combinatorial answer that prose cannot enumerate; the root's simulator does it at block level, this does it at the system-call level (ALICE's method in miniature). Shows that DCP-in-the-same-directory is unsafe and the fixes are not |
| Readahead window, before/after (default, doubled, off, random), animated read by read with the source-rule prediction outlined in the caption | 5 x 3 | Reading section 4 | io.stat after every read() (`raw/readahead.txt`); mm/readahead.c v5.10 rules | Reproduces the kernel's algorithm independently against the device counters: all 20 and 13 requests match |
| fsync vs fdatasync vs sync_file_range stepper on one 4 KiB overwrite, layer by layer | 4 x 2 | Reading section 6 | order from fs/ext4/fsync.c and fs/jbd2/commit.c; totals measured | Explains why the measured costs differ (journal commit or not, flush or not) and why sync_file_range is not durable |
| Writeback timelines (dirty, writeback, device, program) for eight runs | 4 x 3 | Reading section 5 | memory.stat and io.stat every 100 ms | Shows the surprise: 2 to 32 s for the same 16 MiB; throttling in the 1.5 GiB run |
| Durability cost bars, ext4 vs tmpfs, append vs overwrite, log scale | 4 x 3 | Reading section 6 | `raw/synccost.txt` | The fdatasync-on-overwrite win and "nothing to flush" contrast |
| Checkpoint bars with dirty-after | 4 x 3 | Reading section 11 | `raw/ckpt_time.txt` | Cost of safety (+102 ms on 263) and the dirty data plain saves leave |
| Queue-depth bars with Little's law check | 3 x 3 | Reading section 1 | fio | Throughput vs latency vs queue depth in one view |
| Small files vs one file bars | 3 x 3 | Reading section 3 | `raw/meta.txt` | Metadata cost, 56x cold |
| Clickable storage stack with "write() returns here" and "flush passes here" lines | 3 x 1 | One screen | none | The map for the whole page |
| Real debugfs output of an ext4 inode and extent | 3 x 3 | Reading section 3 | `raw/fsimage.txt` | The inode stops being abstract |

## Rejected
- A second writeback "replay" tab (animated cursor over the timelines): the static chart with a run selector already shows everything; an animation added nothing.
- A real crash test with dm-flakey or dm-log-writes: needs privileges (device-mapper); the root brief forbids privileged containers.
- Re-animating one write's journey with a Dirty counter: the root's section 7 already has it; linked instead.
- A block-level crash simulator: the root's OS simulators tab owns it; the Crash lab is one level up.
- NVMe queue animation: no NVMe device here and nothing measured; a static description with the spec link teaches enough.

## What the methodology lacked
Nothing structural. One addition worth recording: when a measurement contradicts the textbook (writeback timing), keep the contradiction, repeat the run several times, show the spread, and label the explanation "likely, not traced" rather than choosing one run.

## Rebuild of 2026-10-24 (teaching contract)
Kind of concept decided the form. Added:
| Visual | Kind | Placement | Data | Why |
|---|---|---|---|---|
| Hero: how far each call pushes data and metadata, with the power-cut line | static annotated diagram | top | measured medians (`raw/synccost.txt`) | the page's core idea in one picture; replaces the clickable stack map |
| blk-mq software queues to NVMe queue pairs to the controller | static annotated diagram (structure) | section 1 | this VM's queue settings; NVMe spec | the block layer and NVMe had no picture |
| FTL remapping and garbage collection, write amplification counter | stepper (process) | section 1 | illustrative, OSTEP ch. 44 | write amplification is a mechanism with no visual before |
| VFS objects over the real ext4 image (fd, file, dentry, inode, extent; a hard link) | static annotated diagram | section 2 | `raw/fsimage.txt` | the debugfs dump becomes a picture; the dump moves to a closed block |
| fsync error reporting, before 4.13 and with errseq_t | before/after stepper | section 5 | LWN, lib/errseq.c | the fsync failure story was prose only |
| One jbd2 commit under data=ordered, journal, writeback, with the crash outcome per step | stepper with mode toggle | section 7 | fs/jbd2/commit.c, ext4 docs | journaling's order was prose and a table |
| Where the bytes are copied: buffered, O_DIRECT, GPUDirect Storage | static before/after diagram | section 8 | open(2), GDS overview | the replaced path against its replacements, side by side |
| NFS close-to-open across ranks and a restarted node | static sequence diagram | section 9 | nfs(5) | cross-node visibility is the semantics a checkpoint depends on |
Moved: the Crash lab tab into Reading section 6 (it explains atomic replace; the every-point grid is closed). Removed: the clickable stack (the hero replaces it) and the glossary (term names without definitions; the new-terms list replaces it).
Rejected: a guarantees matrix across ext4, NFS, Lustre, object stores and FUSE (several cells, such as rename atomicity on NFS and Lustre, have no source on this page and would have been guessed); a photo of an NVMe drive or SSD board (the page is about mechanisms, and no openly licensed image would teach the queue or FTL behaviour better than the diagrams; none added).

## 2026-11-07: the split layout and 3D stages (renderer v2)
Built as 3D stages, each with a step list on the left: Fig. 1 hero (the layers a write crosses, four calls, the power cut), Fig. 2 readahead (128 pages of the file as tiles on the page-cache plate, every measured request streaming up from the device), Fig. 3 writeback (three measured runs side by side: fresh, primed, fsync), Fig. 4 one overwrite through fsync, fdatasync and sync_file_range (three step lists), Fig. 5 the safe save (temporary name, fsync, rename, directory fsync, directory entries in the cache and on disk), Fig. 6 one jbd2 transaction (memory, the journal as a ring, home locations; three data modes).
Kept 2D, in the right column: queue-depth bars, the blk-mq diagram, the FTL stepper (a flat grid of pages is the clearest picture of erase blocks), the VFS diagram, the small-files bars, the writeback timelines (curves over time), the durability cost bars (log scale), the errseq_t before/after stepper (a table of four states), the traces and the crash lab (text), the data-path diagram, the fio table, the NFS sequence diagram and the checkpoint bars.
Rejected: a 3D blk-mq queue scene (nothing measured moves through it here: the disk is virtio, so the NVMe part is from the specification); a 3D crash lab (its answer is a list of outcomes per crash point, which reads best as text); a photo of an SSD or a platter (nothing on the page depends on what the hardware looks like).

## Lesson 15 (2026-12-31)
Built: from the name to the byte (animation), who leads to the inode, five pages with room for five and four, read-ahead (animation), the way of a write, 40 pieces with the kernel's marks, layouts, two ways, the queue, the calculator. Left out: a replay of write-back page by page (the chart of the pieces says it), a drawing of flash chips (hardware's page owns it).
