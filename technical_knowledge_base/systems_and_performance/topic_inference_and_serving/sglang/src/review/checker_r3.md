# Checker v3, lesson 7 (SGLang)

## Per section: correct and complete?

**Intro/puzzle.** Correct and complete. Nothing added.

**1 Runtime.** Correct. Skipped: the 0.743 "as run" figure (aside only) and the vLLM 90% / trial-step sizing. Nothing added.

**2 Radix cache.** Correct and complete. Skipped only the eviction detail that a parent becomes a candidate once childless. Nothing added.

**3 Radix vs blocks.** Correct (27 tokens/request, 78.4%, formula, tail-first freeing all match). Skipped: in the scarce run both engines had 18 whole-document hits, SGLang's other requests reused only the 14 template tokens, and vLLM's 8 partial hits (640 to 896 tokens) are "the whole difference". Nothing added.

**4 Scheduling.** Correct. Skipped: vLLM arrival order 59.9%; fcfs 49.0% at 192 (within repeat spread); dfs-weight 86.6% in 1.5 s at 96; ceilings 88.5% and 92.8%; that the 77.9% comes from the first 64 going in arrival order and the last 128 sorted. Reader's "finished 3.5 times sooner" is stated for the scarce 96-question case only (fine here, but not for the roomy control).

**5 Prefill-first.** Correct and complete. Nothing added.

**6 Trade.** Two problems.
- Wrong attribution: "vLLM spreads each wave over about 16 mixed steps of about 128 ms, so first tokens come at 383 ms". The lesson gives 383 ms because most requests arrive into a loop already running (aside, "likely, not measured"); from idle, 64 at once, vLLM's first token is 1,119 ms.
- Overstated: "counted exactly by the pause rule". The lesson's count gives 1,052 ms vs 1,073 measured and 978 vs 986, so it is close, not exact.
- Skipped: the five-server setup and both controls' numbers beyond the medians, that mixed SGLang has worse tails (p99 144/150 ms, longest 86/109 vs 72), mixed + 2,048 chunk giving vLLM's closed-loop numbers (389 ms, 130.2 ms), Little's law (~28 decoding), the 28 of 256 answers with no pause, the 256-user pool result.

**7 Routing.** Correct. Skipped: exact-tie break by queued prefill tokens, the consequence that the trace's chat turns (320 to 954 tokens) never become candidates, the one-shared-system-prompt case sending every request to one replica. Nothing added.

**Summary.** Correct. Skipped the router row and the 256-user row of the table.

## Where the lesson itself is probably unclear (from the explanations)

1. **Section 6 mechanism.** The reader never states why SGLang's waves stay packed while vLLM's spread (all 64 prompts finish prefill before any decode step), nor why throughput is equal on both engines. The lesson measures both but never says why. The 383 ms misattribution comes from the main line lacking the "arrive into a running loop" reason.
2. **Section 4 vs 2.** Section 2 says a request enters the tree "when it finishes"; section 4 says held-back requests find the shared part "next time". The reader asked which it is (after prefill or after the whole answer). Real ambiguity.
3. **Section 1 memory sizing.** 0.772 origin, "applied to free memory not the card", "pool" and the new sense of "slot", and 14.3 GiB vs the course's 14.14 GB are not reconciled in the main line.
4. **Section 2 word clash.** Tree "key"/"value" vs attention keys and values (the Tempting line helps only partly).
5. **Section 7.** The default 1,024 gate means the chat trace used to motivate routing would never trigger it; the reader asked what keeps a conversation on its replica. "Least work first" name suggests total load but load is ignored except for ties.
6. **Section 3 scarce case.** The main line does not say requests were sent one at a time (aside only), while section 4 sends a similar trace as a burst.
7. Minor: why 100 ms is the gap threshold; why 32 tokens and 1,024 tokens are the gates.
