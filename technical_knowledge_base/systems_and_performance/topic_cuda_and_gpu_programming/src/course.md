# CUDA and GPU programming: course plan

Plan of 2026-12-25, APPROVED by Khalid on 2026-12-27: built and published on our own, reported at the end.

Level: fully from zero; C++ is explained where it first appears. Goals: build, internals, judge and debug, interviews. Way of working: as PyTorch (one approval, then autonomous). Cards: card 0; both cards for short runs when the other session does not use its card; the hardware profiler.
Spine: the small GPT of the PyTorch course (3,186,944 parameters). You replace its operations with kernels of your own, one after the other. Each has to give PyTorch's answer first, and is then made fast. In the end your kernels run inside the model.

| # | Page | Question | World stage | Slogan | Path |
|---|---|---|---|---|---|
| Part 1 | Write a kernel that is right | | | | |
| 0 | Topic: cuda-and-gpu-programming (root, rebuilt) | What does a graphics card do that a processor does not? | one million squares: a loop, then a kernel | Say what one thread does; launch a million. | core |
| 1 | Your first kernel (programming_model, rebuilt) | What happens between your line and the card? | the square kernel, from file to result | Two memories: copy, launch, copy back. | core |
| 2 | Which thread does which number? (new) | How does a thread find its work? | the scores plus the bias; a last piece that is not full | One formula turns an index into work. | core |
| 3 | Warps: 32 threads, one instruction (new) | Why does an if cost time? | ReLU against a branch with long arms | Same instruction, or wait. | core |
| 4 | Threads that work together (new) | Why is my sum wrong, and different every time? | the sum of the losses | Agree before you read. | core |
| 5 | Is the answer right? (new) | How do you know a kernel is correct? | a write past the end that gives no error | Compare, check the memory, then make it fast. | core |
| Part 2 | Make it fast | | | | |
| 6 | Measuring a kernel (profiling_and_correctness, rebuilt) | How fast is it, and how fast could it be? | the square kernel against the card's two limits | Bytes or calculations: know which one binds. | core |
| 7 | Reading memory (memory_hierarchy, rebuilt) | Why are the same numbers slower in another order? | the weight matrix, by rows and by columns | Neighbours read neighbours. | core |
| 8 | Shared memory: fetch once, use often (new) | How do you read less? | the GPT's matmul, plain and in tiles | Fetch a tile, use it many times. | core |
| 9 | Registers and thread block size (new) | How many threads should run at once? | the same kernel in five launch shapes | Enough waiting threads to hide the wait. | core |
| 10 | Why is this kernel slow? (new) | What does the profiler show that a stopwatch does not? | three slow kernels, one cause each | Ask the counter, not your feeling. | core |
| 11 | What the compiler makes of it (compiler_stack, rebuilt) | What really runs on the card? | the square kernel in PTX and in machine code | Read what runs, not what you wrote. | core |
| Part 3 | The kernels of a language model | | | | |
| 12 | Sums and softmax (writing_kernels, rebuilt) | How do a million threads make one number? | softmax and LayerNorm over the GPT's rows | Halve it until one is left. | core |
| 13 | Fusion: one kernel instead of three (new) | Why is one kernel faster than three? | scale, mask and softmax in one | Do not send it to memory and back. | core |
| 14 | Matmul: yours against the library (libraries_and_tensor_cores, rebuilt) | How far are you from cuBLAS, and why? | the GPT's largest matmul | Measure the distance, then call the library. | core |
| 15 | Tensor cores (new) | Which instruction makes the library fast? | one 16 x 8 x 16 product with one instruction | Small matrices in, not single numbers. | core |
| 16 | FlashAttention, step by step (new) | How does attention run without its large table? | the GPT's attention, plain and online | Keep the running sum, not the table. | core |
| 17 | A 4-bit matrix times one vector (new) | What is the limit when a model writes one token? | one Linear of the GPT in 4 bits | Fewer bytes are the speed. | wider |
| Part 4 | With less C++, and inside PyTorch | | | | |
| 18 | Triton: think in tiles (triton_and_gluon, rebuilt) | What can you leave to a compiler? | softmax and matmul again, in Python | You write the tile; it writes the threads. | core |
| 19 | What Triton and torch.compile decide for you (new) | Who chooses the tile and the layout? | the kernel that torch.compile writes for the GPT | Let it search, then read its choice. | wider |
| 20 | Your kernel inside the GPT (new) | How does PyTorch use your kernel, also on the way back? | training with your softmax and your attention | Right stream, right shape, right slope. | core |
| Part 5 | Around the kernel | | | | |
| 21 | Streams and copies (streams_graphs_and_multi_gpu, rebuilt) | How do a copy and a kernel run at the same time? | the next batch is copied while the step runs | Two queues, one agreed point. | core |
| 22 | CUDA graphs (new) | What if starting a kernel costs more than the kernel? | the GPT writing one token at a time | Record once, start often. | core |
| 23 | Two cards: NCCL (new) | How do two cards add their slopes? | the GPT's slopes on two RTX 5090 | Same calls, same order, on both cards. | core |
| 24 | CUDA: the map (new, read last) | Which cause, which tool, which page? | all kernels side by side, with their distance from the library | From symptom to cause. | core |

25 pages: 0 to 24; 23 core, 2 wider (17, 19).

## Where this course stops (link, never teach again)
- Hardware course: what an SM, a warp and a tensor core are made of; bandwidth and the roofline as hardware; PCIe and NVLink. CUDA shows them from the program's side.
- PyTorch course: lesson 11 (when Python waits), 12 (torch.profiler), 15 (which attention kernel is chosen), 16 and 17 (torch.compile above the kernel), 18 to 20 (DDP, FSDP2, DTensor), 21 (registering an operator). CUDA starts where they stop.
- Operating systems: the caching allocator. Architecture: attention as an idea. Quantization: how 4 bits are chosen. C++ pages: the language beyond what a kernel needs.

## The old pages
- Folders and page ids stay; so links and kept notes stay valid (233 links from other topics lead here, 22 name a section: those are listed for their owners and corrected or handed over).
- Old Reading tabs become Advanced tabs. GPU simulator goes to lesson 9, Compiler explorer to 11, Kernel lab to 13; Launch planner goes to 9 (one calculator instead of three), the divergence widget to 3, Report reader to 10, Config explorer and Compiler stages stay with 18, Layout lab and Instruction atlas stay with 14.
- Most old numbers come from an Apple M1 Pro or from code that was compiled for NVIDIA and never run. What a lesson teaches is measured on the RTX 5090; old Mac numbers stay in Advanced, labelled.

## What the PyTorch course handed over (topic_pytorch_ecosystem/src/course_ops/for_cuda.md)
| Item | Goes to |
|---|---|
| copies CPU to card, pinned memory, waiting for a copy read back, "still waits" only for large copies (lessons 1, 6, 11) | 21 |
| one seed, other random numbers on the card; other numbers with other SM counts; deterministic operations and their price (1, 5) | 5 |
| how a matmul is split, why (2, 4, 5) @ (5, 3) becomes one product (2) | 14 |
| look-up kernels and scattered rows, stretched tensors with a step of 0 bytes, what a jump costs (2, 8) | 7 |
| does .contiguous() in attention copy on a card (8) | 7 |
| how a kernel picks its code by number type; from add to the started program (9) | 20 |
| fused optimisers and the version counter (10) | answered there; 20 links it |
| x*x for the card, building it, one reference for all devices, gradcheck and 16 bits (21) | 1, 5, 20 |
| wrap_triton and Helion on the card (21) | 18, 20 |
| Dynamo and guards in compiler_stack: shorten to links (16, 17) | 11 |
| a graph's outputs are overwritten by the next replay; graphs end at a break (16, 17) | 22 |
| Triton code of a fused kernel; multiply and add joined; phases of the first compiled step (16, 17) | 19 |
| speed of the attention kernels, is_causal against a mask (15) | 16 |
| how NCCL carries its operations, overlap in a trace, memory in two streams, flight recorder names, DETAIL crash (18, 19, 20) | 23 (streams and memory: 21) |
| peak of foreach against fused for DTensor; Trainer, Accelerate and Lightning equal on a card; FlashAttention 4 in torchtitan; .to("cuda") on a module with a plain list | not taken: questions about PyTorch and its libraries, not about kernels |

## Names that would collide
block: "thread block" always in full, the GPT's block is "a layer of the GPT"; graph: "CUDA graph" in full; window: only a piece of text; tile: only a piece of a matrix; kernel: only a program on the card; grid: only the launch.

## Order and prerequisites
0: none (hardware's "Inside a GPU" helps, is not needed). 1 to 9 one after the other; 10: 9; 11: 9; 12: 9; 13: 12; 14: 8, 11; 15: 14; 16: 13, 15 and the attention page; 17: 13; 18: 13; 19: 18, 11; 20: 13 and PyTorch lesson 21; 21: 6; 22: 21; 23: 21 and PyTorch lesson 18; 24: 10, 16, 20, 22, 23.
