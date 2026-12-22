# Lesson plan: lesson 11, More than one GPU: parallel and disaggregated serving

Written 2026-12-22, before the HTML. Reader: has read lessons 0 to 10 and LLM training lesson 6 (or takes its three ideas from a clause here).

- **Question**: when does one model need several GPUs, and what crosses between them?
- **Motto**: Split a model only when it does not fit or the token is too slow.
- **Running world**: the desk with its second card in use. The 7B (fits one card), then the 14B (does not). Two RTX 5090s on PCIe without peer-to-peer: every exchange goes through the computer's own memory. Published datacentre numbers stand beside, marked, never mixed.

| Section | Core idea | Worked case | Evidence | Visual |
|---|---|---|---|---|
| 1 | Replicas or one split model | tokens/s and ms per token, two ways | runs one, rep2, tp2 | bars, and the two curves |
| 2 | Tensor parallelism | a 2-by-4 and a 4-by-2 matrix on two cards; 7,168 bytes a token | the sums themselves (checked in the numbers script) | stepped drawing |
| 3 | The cost of crossing | halves plus 57 crossings, one token against 2,048 | mg_link, prompts; tp2sock as the test that should slow it | stacked bars, predicted and measured |
| 4 | Fit and cache room | 14B: 27.56 GiB of weights against the memory of one card | b14tp2, world big14, b14fp8 | memory bars to scale |
| 5 | Pipeline parallelism | two stages, one batch, then two | pp2, b14pp2 | timeline animation |
| 6 | Expert parallelism | 256 experts over 32 or 144 GPUs, with the spare copies | DeepSeek, published | grid of GPUs, one token's trips |
| 7 | Prefill/decode disaggregation | 12,040 tokens x 56 KiB = 690 MB, seconds by link | pd (NIXL), pdsweep; mg_link copies | measured arrival times, two modes |
| 8 | Choosing a layout | four questions in order | the numbers above | table |

Left to others: NVLink, collectives, topology (hardware lessons 8 and 9); the splits in training, context parallelism (LLM training lesson 6); routing among replicas, autoscaling, cold starts (lesson 12).
Where the plan's three example questions are answered: when a model needs several GPUs (1, 4, 8), what crosses (2, 3, 5, 6, 7), what the second card is worth (1, 3).
Moved whole to Advanced: the earlier Reading (A0 to A9 and Depth), datacentre example on H200s.
