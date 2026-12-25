# DTensor: splitting a layer over the cards

Child of Topic: pytorch-ecosystem. Notion page: `4405c17b0d0d814eb546c22e9e3a3562`.

Interactive page: `index.html`, built from `src/` (`bash src/build.sh`; see `src/README.md`). Lesson 20 of the PyTorch course, a wider lesson that closes Part 4: two ways to cut a multiplication, Shard, Replicate and Partial, the DTensor, when an operation sends a message, `redistribute` and its price, what a cut layer sends on the way back, the small GPT's MLPs shared by two ranks, and the same over FSDP2 on a mesh of 2 by 2. Run on PyTorch 2.16.0 on processor ranks. Tabs: Reading, Advanced (all 28 recorded cases, a rule for your own operation, attention and sequence parallelism, context parallelism, pipelining with a schedule explorer, all of it together), Mesh explorer, Further reading.
