# For the CUDA course

What the PyTorch lessons leave to CUDA, and links from CUDA pages that need new sections. One line per item: lesson, item, where.
- Lessons 16 and 17: `compiler_stack` section 8 teaches Dynamo, a graph break, AOTAutograd and modes; after 16 and 17 publish it can become a short link plus what happens below Inductor.
- Lessons 16 and 17: `compiler_stack` quotes sections 3 and 4 of torch.compile; the numbers change when lesson 16 publishes.
- `streams_graphs_and_multi_gpu` (20_read_h.html, lines 20 and 28) uses old names of the flight recorder's variables.
- Lesson 1: how a copy between CPU and GPU memory works and what it costs; pinned memory in depth; why one seed gives other random numbers on the GPU than on the CPU.
- Lesson 11/CUDA (from lesson 2): how one matmul of 5,636,096 multiplications is split over the cores, and what cuBLAS does; why (2,4,5) @ (5,3) becomes one (8,5) @ (5,3) product; how a look-up or gather kernel reads scattered rows; how a kernel reads a stretched tensor with a step of 0 bytes.
- From lesson 8: cache lines and jumps are counted on the CPU only; what a jump costs on a GPU is open. Whether attention's .transpose(1, 2).contiguous() copies on CUDA (on the CPU it did not).
- From lesson 4: .to("cuda") on a module and the list model moved to the card (two devices) were not run on a card.
