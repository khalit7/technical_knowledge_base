# Lesson 6, expert review v5 (changes only)

No GPU used. Script: `review_work/expert_l6/r5.py`.

## Errors

1. **The 15.2 is not "requests answered".** It appears as "get 15.2 answered a second ... (answer tokens ÷ 256)", in the table header "Measured: requests answered a second" and in the aside's "counted as requests answered". It is answers' worth of tokens written.
   - I rebuilt each request's life from the step log: its prompt ends at step t, and it decodes in steps t+1 to t+255. This reproduces the log's decode count at 975 of 977 steps.
   - On that basis, 212 requests finished in the window (15.15 s): **14.0 a second**. The prompts read are 13.9, and the model's 14.5 is about 3% high.
   - The log has 255 decode tokens per request (137,701 = 540 × 255 + 1).
   - Fix: use 14.0 "requests finished a second (batch full)" in the opening, the figure, the table and the summary. Move 15.2 to the aside.
2. **24.6 is not the line's value at 169,000.** The text says "24.6 ms once ... (the price line's value at ... about 169,000 tokens)". The line gives 25.1 there, as the aside says. Fix: "close to the price line's 25.1 ms at ...".
3. **Section 11's At scale box is empty.** index.html L593 is `<div class="llm"><div class="t">AT SCALE</div></div>`. Fix: put "Data-centre images avoid this ... older drivers." back in the box.

## Doubtful but defensible

- **Section 9.** 6.7 ms is 10.8% of 62.5 ms, but removing it raises throughput 62.5 ÷ 55.8 - 1 = **12.1%**. That is the whole measured 11.6%, not "most". Suggest "removing it gives about 12% more, the measured gap". The 9% is fine.
- **Section 11, "older than the driver's 13.1, so the driver accepts what it builds".** nvcc 13.0.88 is confirmed in `venv` and `venv_fast`. But sm_120-only builds hold no PTX, so the driver need compile nothing. The README's reasons were that no 13.1-or-older wheel exists and that nvcc 13.0 was already installed. Soften the clause.
- **The aside "Why not two calls" says the 3.9/3.3 sentence twice.** Cut one.
- **The fits aside.** "Holding prompts back" now sits before "Both are least squares", so "Both" has lost its referent. Move the holding-back sentence to the end.

## Checked and correct

- **The step model.** b 0.0992, 30.04 per 512, m 24.59, n 775, mixed median 168,656. 62.6/16.0, 69.2/14.5 and 80.0/12.5 hold.
- **0.099 against 0.064.** 660 × 0.034/1,000 = 0.022 ms, and the 0.064 matches lesson 0.
- **The reads.** 17.56 ÷ 3.89 = 4.5; 17.56 ÷ 3.28 = 5.35.
- **The tile.** At FA2 1b32c5c, paged KV forces the split kernel (flash_api.cpp L799), whose `kBlockM = 64` is at flash_fwd_launch_template.h L181.
- **Section 3.** The closed loop has fewer mixed steps (3.7 against 7.8 a second), with more prompts in each (3.42 against 1.79).
- **Section 10.** 4 to 10 ms.
- **Section 1.** 12.63 and 18.76 GiB; ratio 2.97.
- **Section 5.** "row" reads fine.
- **The moved passages.** Nothing else lost from the main line.
