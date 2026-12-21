# Lesson 6 final polish: expert check

## Errors

1. Section 3, Amdahl box ("about 5 points", 0.162, bound 1.19). This double-counts. `render` runs inside `Response.__init__` in every sample: render outside __init__ is 0 in all six raw stack files. Using read_r2 and variant_r0: serialize 11.45% plus resp_init 3.33% is 14.78% before the fix and 1.18% after. The share removed is **13.6%**, so the bound is **1.16**, and the measured gain is 4,513.5 ÷ 3,893.25 = 1.16. The fix reaches its bound, so "less than the bound because the handler now does the encoding" and "equal ... only by chance" are wrong. Fixes:
   - l6_data.py:166 and :169: drop `"render"`, so `sum(g[k] - gv[k] for k in ("serialize", "resp_init"))`.
   - Box: "the fix removes about 14% of the samples: serialize_response's 11%, plus about 2 points of Starlette's building of the response (Response.__init__ with its render: 3.3% before, 1.2% after): at most 1 ÷ (1 − 0.136) = 1.16 times; measured 1.16 times (257 µs a read down to 222): the fix reached its bound."
   - Prose: replace "The gain is a little under ... part of what the encoder cost." with "The gain reaches the most this fix could give (the formula below): the handler's own json.dumps costs little next to the walk it replaced."

## Doubtful but defensible
- "about 4% conservative": true against the nominal 12 (12 ÷ 11.51), but 4.9% against the 12.08 arrivals actually sent. Say "4 to 5%".
- "every reply met it up to 15 ..., but only past the GPU's ceiling" can be read as "met only past the ceiling". Reword: "the looser pair admits more only at 13 to 15 a second, past the ceiling".
- "its 256 streamed tokens being 256 small writes" reads as a measured explanation of the 13.24 ms; it is not one. Say "a message streams its 256 tokens as 256 writes".

## Checked and correct
- Inference l5.json: at 12 offered, 11.512 served, all good, p99 first token 213.6 ms, every arrival served. At 14, 13.258 served and 49.5% good (6.566). At 15, 16 and 18: 13.9, 14.09, 14.09. Mid-40 s median 13.59. The looser pair is all good up to 15 and 62% at 16. MLPerf's pairs match the rules extract.
- Steps 1, 2 and 6 to 8: 222 and 889; 0.2815 and 13.242 ms (run cpu medians); 3.19 cores; 257 µs; 19.3, 20 and 30 GPUs; $42.10, 99.0%, $0.000101, 3.0 times; 53 GPUs.
- Section 3: the socket write under uvicorn's send is 3.3%; the encoder's own time is 10.3% raw; serialize is 11.45%.
- Section 4: 640 ÷ 915 = 70%; about 84% of the slowed fleet (about 766; 764 is within noise).
- Section 6: all nine table cells recomputed; the headers match the formulas.
- The summary's 80% caveat, the Postgres and Redis line, and the goodput and operating-point definitions are consistent with the rest of the page.
