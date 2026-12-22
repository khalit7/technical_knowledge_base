# Expert check, lesson 9, final polish (changed sentences only)

## Errors

1. **Section 7, "Tempting, but wrong": "the newer build, which alone took the M2 Ultra from 94.27 to 125.21".** Not alone: the source row (discussion #4167) is "c1d0e7a + FA", flash attention on. The polish cut "(flash attention on)" but kept "alone". Fix: "but on the newer build, which with flash attention (a faster attention routine) on took the M2 Ultra from 94.27 to 125.21: chip and build cannot be separated here."

2. **Section 6, figure caption: "the KV cache is 29% of the card memory the server uses"** now contradicts the changed box (7.04 GB, 27%). Fix: "the KV cache is 29% of the 6.4 GB the log lists (27% of the 7.04 GB nvidia-smi shows)".

## Doubtful but defensible

- Section 6: "(the log's 589 MiB unaccounted, ...)" is hard to parse. Clearer: "(the gap is 589 MiB the log calls unaccounted, likely the CUDA context)".
- Section 3: "That is enough" is shown for the steps only; the minimums (m from 37 to 63) are set within 1.4%.
- Section 3: Q2_K and Q5_K also store a lowest value. The page's wording allows that; `src/README.md` ("Q4_K's alone") does not.
- Summary table: "5.16 GB (nvidia-smi) ... 6.4 GB by its log" mixes two counts; 7.04 GB is like for like.
- Section 5: the KV cache sits beside its layer by default; `--no-kv-offload` keeps it in system memory.

## Checked and correct

- Section 3: 42 to 63, ratio 1.50, 0.5 ÷ 42 = 1.19%; Q3_K and Q6_K store a scale only.
- Section 5: cache placed by `model.dev_layer(il)`. Weights 2.56 and 3.66 GB. Peaks 4,245 and 4,158 MiB = 4.45 and 4.36 GB, both at 256 tokens. Level at 9,165 tokens; 6.22 and 5.98 GB at 32,768. 340.2 against 62.2 tokens a second; perplexity up 6.2%; 87.7%. The bars plot weights.
- Opening 2.3 times (27.54 ÷ 11.98); section 5's 2.2 (÷ 12.31).
- Section 6: 6,714 MiB = 7.04 GB; KV cache 26.7%; gap 589 MiB; the Ollama paraphrase matches the logged error.
- Section 4: 3.90 against 4.09 ms.
- Section 7: the split share sentence; M5 Pro 83%, Max 75%, Ultra 56% beat older rows of their class (at most 71, 63, 45%).
- Summary, terms table, Advanced: no other conflict found.

CPU only; no repository file edited.
