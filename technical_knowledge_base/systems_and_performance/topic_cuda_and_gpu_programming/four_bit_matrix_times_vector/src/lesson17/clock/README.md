# The clock while these kernels run (2026-12-28)

`mhz2.cu`: the page's kernel for several vectors (8 vectors, 4 rows) six times: 611 µs at 2,504 MHz in the first measurement, 679 µs at 2,191 MHz in the sixth, about 1.5 million ticks each; nvidia-smi: 600 W, reason "power cap" (Advanced, A3).
`mhz.cu`: ticks and clock read inside the kernel, with 170 thread blocks that stay. 16 vectors: 2.0 to 2.1 GHz, 2.1 million ticks, longest entry 1.28 (1.6 times); 32: 2.3 GHz, 4.9 against 3.16 (1.6 times); 64: 2.55 GHz, 14.8 against 12.6 (1.2 times) (section 7).
