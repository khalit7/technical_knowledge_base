# PyTorch: course plan

Approved by Khalid on 2026-12-24, with the CUDA boundary table below.

Level: fully from zero, for someone who uses PyTorch daily and never studied it. Goals: build, internals, judge and debug, interviews. Same way of working as databases: one approval, then autonomous.
Spine: one training script, opened line by line. World: a next-character model on Alice in Wonderland; starts as a 43 x 43 table trained by hand, becomes the topic's existing tiny GPT (src/model, 3,186,944 parameters), ends on two GPUs. Same model as the old pages, so old recordings stay valid in Advanced tabs.

| # | Page | Question | World stage | Slogan | Path |
|---|---|---|---|---|---|
| Part 1 | Write a model that learns | | | | |
| 0 | Topic: pytorch-ecosystem (root, rebuilt) | What does PyTorch do that NumPy does not? | the table model, by hand in NumPy, then in PyTorch | You write the forward pass; PyTorch does the rest. | core |
| 1 | Tensors: shape, dtype, device (new) | What exactly is a tensor? | eight characters become a (2, 4) tensor | Before the values, check shape, dtype, device. | core |
| 2 | Combining tensors: indexing, broadcasting, matmul (new) | How do you compute without a loop? | a wrong loss with no error: (8,) minus (8, 1) | It stretched, and it did not tell you. | core |
| 3 | Autograd: slopes for free (new) | Where does .grad come from? | the table's slopes, by hand and by backward() | backward adds; you clear. | core |
| 4 | nn.Module (new) | How does the optimiser find your weights? | layers in a plain list that never learn | If it is not registered, it does not exist. | core |
| 5 | The training loop (new) | What does each line do, and can you resume exactly? | a resumed run whose loss differs | Save everything the next step reads. | core |
| 6 | Dataset and DataLoader (new) | Why is the model waiting? | steps served from an empty queue, counted | Have the next batch ready. | core |
| 7 | A small GPT, and proof that it is right (new) | How do you know your model is correct? | the tiny GPT against a reference with the same weights | Same weights, same input, same numbers. | core |
| Part 2 | What happens underneath | | | | |
| 8 | Storage, strides and views (tensors_dispatcher_and_autograd, rebuilt) | Why is transpose free, and why does view then fail? | one edit that changes two tensors | One block of bytes, many ways to read it. | core |
| 9 | The dispatcher (new) | One a + b: how is the right code found? | "not implemented for" error, followed to its cause | One name, many kernels, one table. | core |
| 10 | Inside autograd (new) | What does backward walk through? | "modified by an inplace operation" | Forward writes the list; backward reads it in reverse. | core |
| 11 | Running on a GPU (new) | Why is my timer wrong, and why out of memory with memory free? | a step that seems to take no time | Python runs ahead; wait before you measure. | core |
| Part 3 | Make it fast | | | | |
| 12 | The profiler (making_training_fast, rebuilt) | Where does the time go? | one slow step, repaired one cause at a time | Measure, change one thing, measure again. | core |
| 13 | Fitting in memory (new) | What fills the card? | the memory snapshot of one step | Keep less, or compute it again. | core |
| 14 | Mixed precision (new) | Which numbers can be 16-bit? | fp16 slopes that become zero | Small numbers for speed, full ones for the sum. | core |
| 15 | Fast attention: which kernel runs? (new) | One function: which kernel runs? | a mask that quietly picks the slow kernel | Same answer, different kernel. | wider |
| 16 | torch.compile: what does it turn Python into? (torch_compile, rebuilt) | What does it turn Python into? | the tiny GPT's block, before and after fusion | Read once, guard it, run it fused. | core |
| 17 | When torch.compile does not help (compile_breaks_and_recompiles, new) | Why no faster, or slower? | graph breaks and recompiles, put in on purpose | Count the breaks, count the recompiles. | core |
| Part 4 | More than one GPU | | | | |
| 18 | DDP: one script, several processes (distributed_pytorch, rebuilt) | How do two copies stay equal? | two ranks, and a run that hangs | Same calls, same order, on every rank. | core |
| 19 | FSDP2 (new) | What if the model does not fit one card? | the tiny GPT made larger, split, saved, reloaded | Gather a layer, use it, let it go. | core |
| 20 | DTensor: splitting a layer (new) | Can two cards share one matmul? | one Linear split by rows and by columns | Say where it lives; PyTorch moves it. | wider |
| Part 5 | Extend it, ship it, choose | | | | |
| 21 | Your own operator (extending_pytorch, rebuilt) | How do you add what is missing? | an operator with a silently wrong gradient | Register it, then check the slope and the contract. | core |
| 22 | Tensor subclasses and modes (new) | How can a tensor behave differently? | an 8-bit weight that Linear cannot multiply | Catch the call before the kernel. | wider |
| 23 | Shipping a model: export and torchao (new) | How does it run without your Python? | the trained GPT exported, 8-bit and 4-bit | Freeze the graph; shrink the numbers; compare the answers. | core |
| 24 | Libraries on top: which lines of your loop does each take over? (libraries_on_top_of_pytorch, rebuilt) | Which lines of your loop does each take over? | the same loop in Trainer, Lightning, torchtitan, with one default that changes the loss | Know the loop, then hand it over. | core |
| 25 | PyTorch: the map (new, read last) | Which tool, which cause, which page? | everything side by side; one step from loop to bytes | From symptom to cause. | core |

26 lessons, 23 core, 3 wider (15, 20, 22).

Old root: sections 1 to 10 to its Advanced tab with ids; Compile lab to 16; Distributed lab to 18; Inside one step and Ecosystem map to 25. Keep src/model, dist/common.py, dist/inputs/ddp_w2.json where they are (children import them). Page ids unchanged: 53 outside pages link in; launching_distributed_training and fault_tolerance_at_scale have distributed_pytorch as prerequisite; 11 links quote its or making_training_fast's sections (list for the owners).
Owners: OWNERS.md row 136 splits over 4, 5, 6, 12 to 15; row 164 over 8, 9, 10; caching allocator stays with OS memory_allocators (11 and 13 use and link it); loss scaling, memory ledger, checkpointing as ideas stay with training precision_and_memory (13, 14 show the PyTorch API and its checks); accumulation with the_training_step; DDP, ZeRO, FSDP, parallelism as ideas with the training course; number formats with quantization; attention with architecture (lesson 7 links it as You need); a run that will not learn with ML fundamentals; kernels with CUDA.
Timing: counts only before lesson 11; lesson 5's and 6's GPU use says in a clause that the timer waits for the card.
Prereqs: 1 to 14 linear (7 also attention page); 15: 14; 16: 12; 17: 16; 18: 11; 19: 18, 13; 20: 19; 21: 10; 22: 21; 23: 16; 24: 14, 18; 25: 17, 19, 21, 23, 24.
Evidence: torch 2.16.0+cu132 (venv ~/kb_data/pytorch/venv; CPU eager and compiled checked 2026-12-24, CUDA eager and compiled checked 2026-12-24 on the RTX 5090: same losses), torchao 0.18.0, triton 3.9.0, transformers 5.27.1, accelerate 1.16.0, peft 0.22.0, lightning 2.6.6, torchtitan 0.5.0, trl 1.20.0. Facts from tagged source and release notes, never memory. Locks: ~/kb_data/shared/two_gpus.txt, folder ~/kb_data/inference/scratch, "bench" = card 0, "gpu1" = card 1.

## Where this course stops and CUDA starts
CUDA (topic_cuda_and_gpu_programming) still has reference pages; a from-zero CUDA course would come after this one. No PyTorch lesson needs a kernel written before.

| Subject | PyTorch teaches | CUDA keeps |
|---|---|---|
| Work running behind Python (11) | when PyTorch waits, how to time a step | streams, events, CUDA graphs |
| Profiling (12) | torch.profiler: which operation is slow | Nsight: why that kernel is slow |
| Fast attention (15) | which kernel gets picked, how to check | how FlashAttention works inside |
| torch.compile (16, 17) | what it does to Python; fusion as an idea | the generated kernel, down to machine code |
| Two GPUs (18 to 20) | the PyTorch calls and hangs | NCCL as a library |
| Your own operator (21) | connecting a kernel to PyTorch, with correct gradients | writing a fast kernel |

- Lesson 21 uses one very small kernel, explained line by line; a CUDA course can make the same kernel fast and plug it back into the GPT.
- `src/course_ops/for_cuda.md` lists what CUDA should pick up: links from CUDA pages whose sections move, and questions the lessons leave to it.
