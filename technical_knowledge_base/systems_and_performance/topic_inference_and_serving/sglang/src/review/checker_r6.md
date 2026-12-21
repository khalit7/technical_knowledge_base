# Checker v6: explanations against the lesson

Overall: the explanations are mostly correct. Errors are few, but the omissions show where a reader skipped the lesson's working.

## Opening
Correct. Slightly incomplete: "SGLang's pause once ... for about a second" drops "about 9 in 10 answers" (the rest have no pause), the median/range (0 to about 2 s), and the 2% throughput claim is only implied by "same tokens a second".

## 1. Runtime
Correct, but skipped: the sizing (7.0 GiB allowance, 9.37 GiB left), "less room, fewer requests at once" (costs throughput at 256 users), and the overlap rule's consequence (results and tree entry come only after the next batch is chosen). The explanation says only "prepares the next batch while the GPU runs the current one".

## 2. Radix cache
One wrong or incomplete statement: "A finished request's prompt and answer ... are added as nodes." The lesson says the prompt enters the tree after its prefill batch's result is processed, so later requests find it while it is still answering; only the answer is added at finish. Skipped: the worked steps (308 reused after the split, 323 on turn 2) and the 62 of 64 match.

## 3. Tree against blocks
Correct. Skipped: the 18 whole-document hits on both engines versus vLLM's 8 partial hits (the whole difference), and that tails go first before the document node.

## 4. Scheduling
Mostly correct. Overclaim: "still won with room ... because arrival order computes the same document side by side." The lesson gives this as the likely mechanism but says the runs "did not separate" it from lpm's main order. Skipped: the 32-token condition, why a follower in the next batch still recomputes (the loop), the 192-question results, the 88.5% ceiling, vLLM's 59.9%.

## 5. Prefill-first
Correct. Skipped: the worked instance (8 decoding + a 512-token prompt, per mode).

## 6. Trade
One imprecise statement: "switching SGLang to mixed steps gives vLLM's numbers." True for medians at random arrivals only; the lesson says its tails are worse, and in the closed loop default-chunk mixing gave 771 ms first tokens, matching vLLM only with the 2,048 chunk. Skipped: 28 of 256 answers with no pause, the 12 ms and 31 ms figures, the 6.3 ms gain, the 256-user pool effect.

## 7. Routing
Correct. Skipped: the router's own default policy is power of two choices (the lesson says so, the explanation does not), "however long its queue" (the 9,200 vs 6,200 case), and "read from source, not run".

## Summary
Correct, but "quick first tokens at random arrivals and one long pause per answer in waves" loses that in waves SGLang's first token is later (1,073 vs 383 ms) and only about 9 in 10 answers pause.

## Where the lesson itself is probably unclear
1. Section 4, in-batch prefix caching: the name suggests sharing inside a batch, "ahead of it" has no stated order, and the recomputation depends on section 1's overlap timing, which section 1 never turns into a concrete consequence. The explanation drops the mechanism.
2. Section 1, overlap scheduler: stated before the tree exists, with no example. The explanation gives no use.
3. Section 6, the 12 ms and 31 ms figures and the 6.3 ms gain (forward references, no origin in the main line).
4. Section 5: "no pause" for mixed steps sits against the opening's 11.9 pauses of about 128 ms; the throughput parenthetical is not reconstructable.
5. Section 7: "default" means both the router's default policy (power of two) and cache_aware's default settings.
6. Summary table, "Chat turns, cache with room": credits the tree, while section 3 says the gap is page size (blocks of 16 gave 78.4%). The explanation's "tree reuses to the token" hides this.
