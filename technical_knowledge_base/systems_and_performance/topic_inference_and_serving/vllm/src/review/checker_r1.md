# Checker, lesson 6 (text_v1) against the cold reader's EXPLAIN BACK answers

## Section by section
No explanation states anything wrong, and none adds anything the lesson does not say. Skips only:

- **Opening:** correct. Skips the workload (512/256) and "the batch stays full".
- **1 Process split:** correct. Skips the process table, tensor parallel 2's four processes, --api-server-count.
- **2 Engine loop:** correct. Skips that a request arriving mid-step waits for the next turn.
- **3 Scheduler:** correct, one omission. Waiting requests are admitted only if nobody was preempted AND fewer than 256 are running; the explanation gives only the first. Also skips "the first that does not fit stops the admissions".
- **4 KV cache manager:** correct. Skips 236,544 positions / 3,696 blocks and the 64% median.
- **5 Model runner:** correct. Skips MRV2 being the only runner since v0.34.0.
- **6 CUDA graphs:** every number right (16.4/14.5 against 16.3/13.9; 4.4, 1.8; 24.6 ms; 1.0 and 1.6 ms). Skips the 30.0 ms prompt term per request, the evenly spaced row (79.9 ms, 12.5 a second), capture cost, the B200 limit. It says the fixed price arises "next to a full batch"; the lesson's fit says "any prompt at all" but notes a lone prompt does not pay it. Not wrong.
- **7 Async:** correct (4%, 7%, 5%; placeholder; max_tokens exception). Skips "at most two steps in flight".
- **8 Knobs:** correct (thresholds, Triton about 12%). Skips the knob table and the backend figures.
- **9 Metrics:** correct. Skips 117 vs 33.5 ms and the 34.8 ms second request.
- **10 Kernels:** correct. Skips the Marlin row, the third library, the 17-minute rebuild, the fresh kernel cache.
- **Summary:** correct and complete.

## Lesson error the reader found
Section 6: "against the 25.1 ms measured below"; the 25.1 ms is in the graphs table above.

## Where the lesson is probably unclear
1. **Sections 3 and 6 (most serious): why prompts per mixed step differ.** "Random arrivals come one at a time" clashes with the opening's full batch and queue, where admissions follow finishes, not arrivals. Why the closed loop finishes in bunches (first wave about four at a time, identical 256-token answers) is never said. The puzzle's answer reads as asserted.
2. **Section 6, the step model.** It holds near a full batch (compute-bound, lesson 3); this appears only in the summary formula. "Requests a second = 1,000 / GPU ms per request" is never written. Why attention cannot be in a piecewise graph is not given.
3. **Section 8:** three numbers for one setup (4,118; 4,128; 4,173), only the last explained. "The world" is used in the opening and sections 4, 8 and 10 undefined.
4. **Section 10:** "the three libraries" names two; why sm_80 machine code cannot run on sm_120 is unstated; Marlin and int4 unexplained.
5. **Section 2:** 5 + 248 = 253, not 256 requests, and 1,800 / 5 = 360 tokens a prompt (pieces), unexplained.
6. **Section 9:** what the leading-space marker is and why a log-probability needs it.
7. **Section 4:** no reason for naming a block before its keys and values exist.
8. **Opening:** why the client asks for log-probabilities "to count tokens".
9. **Section 1:** the coordinator's role; why a tensor-parallel worker holds about as much memory as the single card did.
