# Lesson 7 (SGLang) expert review v1

## Errors

1. **Bounded LPM never engaged.** "past 128 waiting requests it orders only 64 at a time (192 questions: 77.9% …)". The same claim is in the aside, the summary, the terms table and the Advanced tab's "What changed". In 1.0.1, lpm with more than 128 waiting falls back to FCFS (planner.py L366-371; rankers/lpm.py L15). Bounded LPM starts only if `_should_start_batch` (bounded_lpm.py) lets it. The gate's `competition_opportunity` (lpm_opportunity.py) counts only requests of at least 4,096 tokens and needs at-risk prefixes of at least 1.5 times the pool. These ~1,030-token prompts give risk 0, so the gate stays shut (my gate_check.py: allowed False; no bounded activity in srv_l7_sgl_lpm.log). **Fix:** lpm ran FCFS until the queue drained to 128, then sorted. Bounded LPM is for prompts of 4,096 tokens or more.

2. **No pressure guard on the router's default path.** Rule 3, the figure, the aside and Advanced's "What changed" all have one. The v1.0.1 default is `--chat-routing reorg` (cli.rs L266). It refuses the pressure guards and the switch margin ("require --chat-routing legacy", cli.rs L575-583). `cache_aware` defaults to Prefer mode, and the first admitted candidate wins (policies_reorg/cache_aware.rs L360-368; affinity.rs). Ties on uncached tokens go to the lower prefill load. The cited admission.rs L607/L659 is the legacy path. **Fix:** keep the gate, least-uncached-first and the power-of-two fallback. The 1,024/1.5 guard applies only with `--chat-routing legacy`; otherwise load weighs in only with `--affinity-mode balanced`.

3. **"each SGLang answer paused once, for about 983 ms, right after its first token"** (opener, puzzle answer, Tempting). The run shows 0.89 pauses over 100 ms per answer. In repeat 1, 28 of 256 answers had none: each wave's last prefill batch. A pause runs 0 to about 2 s, depending on where the request sits in the wave. The median of 3 is 986 ms; 983 is repeat 1 only, printed beside median-of-3 cells. **Fix:** "about 9 in 10 answers pause once (median 986 ms, 0 to 2 s)".

4. **"keeps back about 7.3 GiB … so the KV pool got 9.37 GiB"**: 31.84 − 7.3 − 14.3 = 10.2. The slack is pre-load free memory × (1 − 0.772) = 30.68 × 0.228 = 7.0 GiB (kv_cache_configurator.py L3655-3673), and 30.68 − 14.3 − 7.0 ≈ 9.4 ✓. As run, (weights + pool) / card = 0.743, not 0.772.

5. **Section 5: "except for requests that ask for log-probabilities, which are never mixed"**. One such request in either batch turns mixing off for the whole step (scheduler.py L5778). The aside has this right.

## Doubtful but defensible

- The sgl_mix2048 server had a 230,790-token pool (fraction 0.868), and the page does not say so. This is harmless at 64 users or 8/s. It also backs the 256-user "pool" explanation: that server ran all 256 at 4,493 tok/s. Worth stating.
- The roomy control (85.5% against 77.5%) is one repeat, under a section headed "medians of 3".
- DeepSeek At scale: add 2,000-token inputs, batch 256, and decode measured on 9 of the 12 nodes.
- InferenceX in Reading: FP4 and "matched concurrency" are missing.
- "6.3 ms sooner" is 6.4 unrounded. "The rest only the 14 tokens": one request reused 0.
- The fcfs and vLLM burst96 repeats spread 26% and 20%, so 45.9% against 59.9% is weak (already hedged).
- Advanced "Interview rehearsal" gives v0.5.21 gateway defaults in the present tense.

## Checked and correct

- Every cell in section 6 and its aside against the five trade JSONs, including 256 users, running_max 228/256 and e2e 3.47-3.60 s.
- Prefix: 27,188 / 25,472 / 26,800 of 34,182. The block formula matches 64 of 64 for both vLLM runs, and the tree formula 62 of 64. Tight: 18 × 960 plus 8 partials (640-896), 36.9% and 46.3%.
- Order medians, and the 88.5/92.8% ceilings (I get 88.6/92.8).
- Startup log, KV GiB, 56 KiB per token, 9.48/9.53/9.73 ms (numbers.json).
- Every cited line in SGLang 1.0.1 and vLLM 0.35.0 except those above, and the router defaults (types.rs L741-770).
- The tree semantics; the check-yourself answers.
- The Advanced frontend code block: run on 1.0.1 on GPU 0, it works (fork, gen, select).
