# For the CUDA course

What the PyTorch lessons leave to CUDA, and links from CUDA pages that need new sections. One line per item: lesson, item, where.
- Lessons 16 and 17: `compiler_stack` section 8 teaches Dynamo, a graph break, AOTAutograd and modes; after 16 and 17 publish it can become a short link plus what happens below Inductor.
- Lessons 16 and 17: `compiler_stack` quotes sections 3 and 4 of torch.compile; the numbers change when lesson 16 publishes.
- `streams_graphs_and_multi_gpu` (20_read_h.html, lines 20 and 28) uses old names of the flight recorder's variables.
- Lesson 1: how a copy between CPU and GPU memory works and what it costs; pinned memory in depth; why one seed gives other random numbers on the GPU than on the CPU.
- Lesson 11/CUDA (from lesson 2): how one matmul of 5,636,096 multiplications is split over the cores, and what cuBLAS does; why (2,4,5) @ (5,3) becomes one (8,5) @ (5,3) product; how a look-up or gather kernel reads scattered rows; how a kernel reads a stretched tensor with a step of 0 bytes.
- From lesson 8: cache lines and jumps are counted on the CPU only; what a jump costs on a GPU is open. Whether attention's .transpose(1, 2).contiguous() copies on CUDA (on the CPU it did not).
- From lesson 4: .to("cuda") on a module and the list model moved to the card (two devices) were not run on a card.
- From lesson 9: how a CUDA kernel picks its code by number type ("host_softmax" not implemented for 'Long'); what happens between wrapper_CUDA_add_Tensor and the program started on the card; of 3,129 operators at the CUDA key 1,281 have their own kernel, 967 one shared by all backends, 740 are composite, 141 empty (2.16.0).
- From lesson 6: why a copy from ordinary memory goes through a fixed area, and its cost; with pinned memory and non_blocking=True Python came back before the copy ended (5 of 5), and changing the source too early put zeros in all 16 million places without an error; how to wait properly when reading back (events, synchronize); "Cannot re-initialize CUDA in forked subprocess".
- From lesson 5: use_deterministic_algorithms(True) on a GPU: which operations refuse and what it costs; is CUBLAS_WORKSPACE_CONFIG still needed (the 2.16 pages do not name it); cudnn.benchmark; one seed gives other numbers on GPU models with other SM counts; saving torch.cuda random states for an exact resume.
- From lesson 10: fused optimisers leave the version counter as it is; is that so on a CUDA card too?
- From lesson 18: streams_graphs_and_multi_gpu, 20_read_h.html lines 20 and 28 use old names; now TORCH_FR_BUFFER_SIZE and TORCH_FR_DUMP_ON_TIMEOUT.
- From lesson 10: fused=True leaves the version counter as it is, on the CPU and on an RTX 5090 (2.16.0): inside_autograd/src/lesson10/card.json.
- From lesson 11: "the CPU still waits" (Connecting GPUs in a node) and "cannot run in the background" (CUDA memory hierarchy) hold for LARGE copies from ordinary memory; copies of 4, 32 and 100 kB with non_blocking=True returned at once (l11/copies.log, 2.16.0, RTX 5090).
- From lesson 18: "DDP did not overlap at all, cause not found" (hardware page, Connecting GPUs in a node) was measured on PyTorch 2.15.0; the 2.16.0 notes say "Stop get_future() on nccl work from blocking the stream, restoring DDP overlap". Measure again.
