# Cold read, lesson 2 (text_v2), as a newcomer who knows only hw0, inf0 and inf1

## Opening: Where we are, the question, the picture

1. LOST AT: None in the main line. The recap is in lesson 0 and 1's words. The setup paragraph is the heaviest part ("Setup: the desk (vLLM 0.35.0 with FlashAttention 2 ...); prefix caching (...) off for the 16 questions"). It glosses each term, but I can't yet tell why prefix caching matters for the 16 questions (section 9 says why).
2. UNEXPLAINED: "the 7B's own scores for every token" (scores are only defined in section 1); "FlashAttention 2" (glossed only as "its attention program"); "the Advanced and Sampler lab tabs"; "src/runs/l2_desk.json and l2_det.json" (file names, noise for a reader); "the 16 questions" in the setup, before I know what they are (the table explains them a few lines later).
3. EXPLAIN BACK: Lesson 0 served one polar-bear question on the desk (the 7B in bf16 on vLLM 0.35.0, one RTX 5090). Lesson 1 split it into prefill and decode, with a KV cache of 56 KiB per token and 9.73 ms per answer token. This lesson asks how a pass's output becomes one token. It starts from three observations. Random draws give different answers, and the same seed repeats one. Always taking the most likely token gives the same answers alone but different ones among 48 other questions. A JSON request comes back wrapped in a Markdown fence unless a JSON schema is given.
4. QUESTIONS:
   - "14 of the 16 changed when the same questions were sent among 48 others": isn't "always the most likely token" deterministic? (Set up on purpose; answered in section 9.)
   - "given the same seed (a number that fixes the random draws) three times, it wrote one answer three times": would the same seed give the same answer on a busy server too? (Answered only in an aside of section 9.)
   - "the same weights, given a JSON schema ..., wrote clean JSON": does the schema go into the prompt, or does something outside the model enforce it?
5. MISCONCEPTION: That the 14 changed answers are bugs or errors, or that the GPU itself is random.
6. FOLLOW: 5

## Figure: The end of one decode step

1. LOST AT: None. It is a picture of the order of the nine ideas.
2. UNEXPLAINED: Nothing beyond the boxes' names, which the sections define.
3. EXPLAIN BACK: The nine ideas run in vLLM's order for one token, after prefill and the decode pass. Batching is left to lesson 3.
4. QUESTIONS: "in the order vLLM 0.35.0 runs them for one token": do other engines use the same order? (Answered partly in section 4: llama.cpp differs.)
5. MISCONCEPTION: That the numbering of the sections is the run order. In fact the grammar mask (6) runs before the processors (5) and temperature (3), as the summary's order shows.
6. FOLLOW: 5

## 1 Logits and softmax

1. LOST AT: None in the main line. The nearest stop is "152,064 is a multiple of 128": why would makers want a round size? It says "nothing to do with the padding", but not what the round size is for (GPU efficiency is my guess, and the page doesn't say so).
2. UNEXPLAINED: "a round size larger than the vocabulary (152,064 is a multiple of 128)", with no reason given; "max_logprobs"; "the 152,044 rows outside the top 20", where the figure lists the top 12 and the text explains the number 20 only later, as vLLM's 20 log-probabilities; "z.float()" in the code (why convert to float32 before softmax? The sources mention float32 logits, the text does not); "lm_head"; "revision a09a354" (sources).
3. EXPLAIN BACK: The model outputs no token. Its output layer, a 152,064 × 3,584 matrix, turns the last position's hidden vector into 152,064 logits, one per vocabulary row: 151,665 are real tokens and 399 are spare rows that are never chosen. Softmax turns the logits into probabilities. Only differences matter, so a gap of 1.0 means e^1 = 2.72 times as likely, and adding a constant to every logit changes nothing. At token 146, "Compact" (19.25) gets 30.4% and "Small" 11.2%. vLLM's own log-probabilities differ slightly from Hugging Face's, because the two programs add in different orders.
4. QUESTIONS:
   - "the two programs agree on the most likely token at 354 of the 359 positions": if they disagree at 5 positions, why did the answer stay the same? The full logits were computed over the desk's own answer, so a disagreement never makes the answers part here. The page doesn't say so, and I had to work it out.
   - "Most steps are far more certain than this one: ... over 99% at 95 positions": what makes a step uncertain? Is it the start of a new item, as here?
   - "Llama 3.1 70B ... 2.10 GB in bf16, multiplied at every decode step" (aside): is the output layer for all positions computed in prefill too, or only the last one?
5. MISCONCEPTION: That the 152,064 logits are already probabilities, or that a logit's absolute size (19.25) means something on its own. The page answers both, but the logit table sits right beside the probabilities.
6. FOLLOW: 4. The "Where these numbers come from" paragraph (HF against the desk, max_logprobs, 354 of 359, 0.75 drift, a forward reference to section 9) is provenance in the main line, and it slows the reading down.

## 2 Greedy decoding and sampling

1. LOST AT: Main line: "sampled with the temperature (how flat the draw is made), top-k and top-p (two cuts of the unlikely tokens) from the 7B's own configuration file (0.7, 20 and 0.8 ...)". These are forward references, glossed well enough to read on. In the aside: "add to every logit a random number made from a hash ..., and take the largest". Why adding noise and taking the max equals drawing from softmax is sent to Advanced A8, and the noise's distribution (Gumbel) is never named.
2. UNEXPLAINED: "Gumbel-max" (aside), with no word on what kind of random number it adds; "FlashInfer's fused sampler"; "processed log-probabilities" (aside); "best-of-n, majority vote: Test-time compute and reasoning" (a page I don't know); "beam search ... (Advanced A1)", which the main line describes only as "keeps several candidate answers at once"; "always taking the top token tends to repeat itself" (claim, with the evidence in Advanced).
3. EXPLAIN BACK: Greedy takes the argmax every step, and temperature 0 means greedy. Sampling draws each token with its probability, like a ruler where each token's stretch is its probability and a uniform u picks one. A seed fixes the u's. On the desk, three unseeded samples gave three different answers. Three with seed 1234 gave one answer, which left greedy at token 14. Everything from the logits to the chosen token is the sampler. Decoders are search (greedy, beam) or sampling. Greedy suits extraction and measurement, sampling suits open-ended text and several answers.
4. QUESTIONS:
   - "Sampling for open-ended text, where always taking the top token tends to repeat itself": why would the most likely token lead to repetition? No reason is given in the main line.
   - "Three requests with seed 1234 gave one answer three times": would they still match with other requests in the batch, or on another vLLM version? (Answered in a section 9 aside: not guaranteed.)
   - "vLLM uses the fused sampler only when ... none has a seed" (aside): so does adding a seed change which algorithm draws my tokens, and therefore the answers' statistics? The aside says both are exact, so presumably not, but it's worth one line.
5. MISCONCEPTION: "A seed makes a request reproducible everywhere." The main line says "a seed makes the draw repeatable" and does not warn that the logits it draws from can change with the batch (only an aside in section 9 does).
6. FOLLOW: 4

## 3 Temperature

1. LOST AT: None.
2. UNEXPLAINED: "_temperature_kernel in v1/worker/gpu/sample/gumbel.py" (code reference, harmless); "pass@1", "pass@100" (glossed in the aside); "its batch, lesson 3": "if no request sharing the pass ... asks for any other setting, the logits are not processed at all". Fine, but it is the first hint that one request's settings depend on the others in its pass.
3. EXPLAIN BACK: Temperature divides every logit by T before softmax, so a gap of d becomes d ÷ T. Below 1 the top tokens gain, above 1 the tail gains, and T 0 is defined as the argmax. At token 146 the tail beyond the top 20 holds 0.14% at T 0.5, 11.6% at T 1 and 83.5% at T 2. That is because 152,044 tiny tokens add up once the distribution is flattened. So a higher temperature makes every unlikely token more likely, mostly noise, which is why it is paired with cuts.
4. QUESTIONS:
   - "0.7 (the 7B's own setting)": how did the model's makers choose 0.7? Is there a rule, as with Codex's 0.2 against 0.8?
   - "A request at temperature 0 is greedy ... if no request sharing the pass asks for any other setting, the logits are not processed at all": does a greedy request cost more when it shares a pass with sampled ones?
   - "at T 2 a draw lands outside the top 20 five times in six": once one nonsense token is drawn, does the answer recover or derail?
5. MISCONCEPTION: That T is applied to the probabilities (raising them to 1/T is equivalent, but people often think of "scaling probabilities linearly"). Or that T 0 means "divide by zero". The page handles the latter.
6. FOLLOW: 5

## 4 Truncation: top-k, top-p and min-p

1. LOST AT: None in the main line. One run-on sentence slows me down: "Min-p 0.1 keeps the tokens with at least a tenth of the top token's probability, not those above 10% of the total, its cut moves with the top token, and it stays small at any temperature: 26 at T 2". It reads as two sentences joined by a comma. In the aside: "a Triton kernel ... narrows down a threshold by a pivot search", where "pivot search" is not explained.
2. UNEXPLAINED: "pivot search" (aside); "Triton" (glossed in the aside); "llama.cpp ... applies temperature last, so its cuts see T 1": is that better or worse? Sent to Advanced A2. Also "top-p keeps the token that crosses p", which appears only in the sources, though the definition's "at least p" says the same.
3. EXPLAIN BACK: Truncation keeps some tokens, sets the rest to −∞ and renormalises. Top-k keeps a fixed count. Top-p keeps the smallest top set reaching probability p, so it follows the tail's shape and can keep tens of thousands of tokens at high temperature (14,959 at T 1.5 for p 0.95). Min-p keeps tokens within a factor min_p of the top token, which stays small (12 at T 1.5, 26 at T 2). vLLM applies temperature, then min-p, then top-k followed by top-p on the renormalised remainder, then the draw. The 7B's settings keep 4 tokens at token 146 and 1 at token 75.
4. QUESTIONS:
   - "In vLLM 0.35.0 a request's logits go through temperature, then min-p, then top-k and top-p together": why this order? Does putting min-p before top-k ever change the kept set? (Both cut from the top, so I'd guess the order between them rarely matters, but the page doesn't say.)
   - "llama.cpp ..., by default, applies temperature last, so its cuts see T 1": which order is the better design, and would the same settings give a different answer on llama.cpp?
   - "With a high temperature, pair top-p with top-k, or use min-p": is min-p now the recommended default? The sources mention "the dispute over min-p's evaluation" only in Advanced.
5. MISCONCEPTION: That top-p 0.8 means "keep 80% of the tokens", or that min-p 0.1 means "keep tokens above 10% probability". The page warns against the second, but in a run-on clause.
6. FOLLOW: 4

## 5 Logit processors and repetition penalties

1. LOST AT: Main line, "Reading the table. '64 users' means 64 clients ... so it is lower than 64 ÷ 18.11 ms = 3,533 (how the difference splits between those parts was not measured)". I can follow it, but I have to stop and work out why there are two kinds of column, and the comparison with lesson 0's 2.5 times takes me away from the subject (the sampler).
2. UNEXPLAINED: "pr" in the formula (the presence penalty's value, never named as a symbol in the text); "--generation-config vllm"; "Custom processors", "Thinking budget" (glossed in the aside); "closed loop" is used implicitly; "the format mask ... model_runner.py" (sources). One number doesn't add up: "the penalty adds 0.01 and 0.04 ms more", but the table gives 18.31 − 18.26 = 0.05 ms at 64 users (rounding, perhaps, but a reader checks).
3. EXPLAIN BACK: Logit processors edit the logits before temperature and truncation. Logit bias adds a fixed number per token. The repetition penalty divides a seen token's positive logit by r and multiplies a negative one, counting the prompt too. Frequency subtracts f per earlier use in the answer, presence subtracts once. At token 150 the right word " Polar" is a repeat with logit 26.875. Dividing by 1.05 subtracts 1.28 and flips greedy to " Their". The 7B ships with 1.05 in generation_config.json, and vLLM applies it unless the server opts out. The whole sampler costs under 1% of a decode step.
4. QUESTIONS:
   - "The repetition penalty r divides the logit": why divide rather than subtract? It makes the penalty depend on the logit's size ("The bigger the logit, the more a repetition penalty subtracts"), which seems arbitrary. Is that intended?
   - "vLLM 0.35.0 applies those to any request that does not set them": so a plain vLLM server silently applies repetition 1.05 to my greedy requests? Does temperature 0.7 also apply when I send no temperature, so that "default" is not greedy?
   - "Sampling instead of greedy adds 0.08 ms per token at 1 user and 0.15 ms at 64 users": if the sampler runs "per request" over 152,064 numbers, why do 64 requests cost only twice one?
5. MISCONCEPTION: That frequency and presence penalties also count the prompt, like the repetition penalty. The page says otherwise only in a closed aside. Or that a repetition penalty only fires on loops (addressed).
6. FOLLOW: 4

## 6 Constrained decoding

1. LOST AT: Main line, "How many tokens the grammar allows, step by step. The figure on the right replays the 19 steps with xgrammar (...; its "auto" setting tries xgrammar first and falls back to llguidance when xgrammar rejects a schema, or to outlines for a few tokenizers and schema features llguidance lacks) set up as vLLM sets it up, on the CPU." Three library names and a fallback rule arrive before the point of the paragraph. Then "the token chosen at that step, ",\n, is one" makes me decode the token's notation. The main line never says how a grammar decides that a multi-character token is allowed. The definition says "can still be completed to a valid text", but the mechanism (positions, a stack) is only in the aside.
2. UNEXPLAINED: "xgrammar", "llguidance", "outlines" (names with no role beyond "library"); "compiling this schema into a grammar" (what compiling produces, before the aside); "pushdown automaton", "stack", "position in the rules" (aside); "␣" (presumably a space); "the vocabulary's 422 tokens made only of whitespace"; "14 special tokens removed" (sources); "first token after 20.1 to 20.4 ms" (TTFT on this run, not named as such).
3. EXPLAIN BACK: Constrained decoding builds a grammar from a JSON schema. Before every token it sets the logit of every token that could not lead to valid text to −∞, using a bitmask over the vocabulary. The model never sees the schema. Without one, the model put 99.71% on a Markdown fence. With one, only 7 opening-brace tokens were allowed at the first step; renormalised, {\n took 99.57%, and from there the model wrote what it wanted anyway. The number allowed swings from 1 at fixed pieces to 147,124 inside a string. Filling a mask took 0.49 to 12.7 µs on a CPU, and time per token did not change measurably on the desk. The mask guarantees form, not facts.
4. QUESTIONS:
   - "The model never sees the schema, only the mask, unless the prompt also includes it: vLLM does not add it to the prompt": should I then also put the schema in the prompt? What happens to field values if I don't? The page states the fact but not the advice.
   - "at 64 users (11.89 against 11.81 ms) ... its 64-user time is not comparable with section 5's 18.1 ms": why is it so much lower here: shorter answers, fewer requests in a step? The page says only that they are not comparable.
   - "why the 6.7 ms compile did not show was not traced": so would a large schema add its compile time to TTFT or not? And "how much they did on the desk was not measured" about overlap: with long, nested schemas at 64 users, does the CPU mask fill ever become the bottleneck?
5. MISCONCEPTION: That constrained decoding is free in every case. The page measured one small schema. The overlap of mask filling with the GPU was not measured, and the compile cost "did not show" without a known reason. A newcomer will take "no measurable change" as a general rule.
6. FOLLOW: 3. The idea itself is clear (5), but the step-by-step paragraph and the cost paragraph with its four caveats ("not comparable", "averaged 79, 127 and 198 tokens", "was not traced", "was not measured") bury it.

## 7 Stop conditions

1. LOST AT: None in the main line. One stumble: "the front end (the process that receives HTTP requests and turns tokens into text, separate from the engine process that runs the model)". Lesson 0 named the front end but not as a separate process, so the two-process split is new here. It is glossed, though.
2. UNEXPLAINED: "stop_reason" (vLLM-specific, glossed in passing); "check_stop in v1/core/sched/utils.py" and the other code references; "frees a finished request's place in the batch", which assumes a batch that requests can leave mid-way, a continuous batch that lesson 0 didn't teach (lesson 0 had static batches).
3. EXPLAIN BACK: An answer ends on the end token (<|im_end|>), a stop token id, a stop string or max_tokens. finish_reason says "stop" for the first three and "length" for the cap, and stop_reason says which string or id matched. Token checks run in the engine's scheduler after every step, which frees the request's place and KV cache at once. Stop strings are searched in the text by the front end, because a string can sit inside a token or across tokens ("Arctic" matched inside " Arctic"). A matched stop string is cut unless include_stop_str_in_output is set, and a stop id's token counts but its text is not sent.
4. QUESTIONS:
   - "on a match, cuts the text and tells the engine to drop the request": the front end is a separate process. Can the engine run one or more extra steps before the message arrives, which the user would never see but the GPU would pay for? The table ("none of the five ran a token further") was one request alone.
   - "the stop id counts as an answer token (38, the last one ' fur') but its text is not sent": is the end token <|im_end|> also counted in the 359?
   - "finish_reason: 'stop' for the first three": how does a client tell a natural end from a stop-string cut without vLLM's extra stop_reason (on the OpenAI API, say)?
5. MISCONCEPTION: That finish_reason "stop" means the model chose to finish. It also covers stop strings and stop ids the request set.
6. FOLLOW: 4

## 8 Incremental detokenization

1. LOST AT: None in the main line. "It keeps back (the longest stop string's length − 1) characters" needs a second's thought for why minus 1: a full match would already have been found. I could work it out.
2. UNEXPLAINED: "DecodeStream", "FastIncrementalDetokenizer" (names); "a small window of recent ids" (Tempting box: how big, and why is a window enough?); "an invisible joiner ... a style mark" (fine, but I don't know whether the bear shows alone first); "hexadecimal" in the figure (known to me).
3. EXPLAIN BACK: The 7B's tokens are pieces of UTF-8 bytes, and a character is 1 to 4 bytes, so a token can end mid-character. Decoded alone, such a token gives "�". The incremental decoder sends nothing until the bytes complete a character: the bear emoji's bytes span three tokens, and " 🐻" is sent with the third. With a stop string, the front end also holds back the stop string's length minus 1 characters until it knows they don't begin the stop string. With include_stop_str_in_output it holds nothing back.
4. QUESTIONS:
   - "sends ' 🐻' when the third token completes the bytes": the polar-bear emoji is a bear plus a joiner, a snowflake and a style mark. Does the user see a plain bear first that later turns into a polar bear?
   - "it keeps back ... 5 for 'Arctic'": is this a delay in characters only, or can a whole token's text sit held back until the next step (one TPOT of delay)?
   - "Decoding the whole answer every time ... costs more as the answer grows": how much more, compared with lesson 0's 0.06 ms per token?
5. MISCONCEPTION: That one token is one character or one word, so the client can always render each streamed chunk on its own.
6. FOLLOW: 4

## 9 Batch invariance

1. LOST AT: Main line, "And bf16 keeps 8 significant bits, so between 16 and 32 neighbouring bf16 numbers are 16 ÷ 2^7 = 0.125 apart". Why 2^7 when it says 8 bits? I have to know that the leading bit is implicit (or that 8 significant bits give 7 steps after the leading 1). Also "A serving engine changes which requests share its pass at every step: a request joins when it arrives and leaves when it ends". This contradicts my only model of batching (lesson 0's static batch, fixed until its longest request ends). The page defers it to lesson 3, but my picture of a "batch" has just changed under me.
2. UNEXPLAINED: "8 significant bits ... 16 ÷ 2^7"; "a GPU splits each sum into pieces chosen for the shape of the whole batch" (why would one request's dot product be split differently when other rows are present? The main line gives no mechanism, such as different tiles or split sums for different matrix shapes); "the same split of long prompts into chunks" (Tempting box; prompt chunking is never introduced); "normalisation" (Thinking Machines aside); "Qwen3-235B-A22B" (the A22B is not explained); "OpenAssistant dataset" (glossed); "22 of them came out different" (aside: in each batch size, or in total?).
3. EXPLAIN BACK: Batch invariance means a request's logits are bit-identical whatever else shares its pass. A GPU gives the same bits for the same batch. But a different batch makes the kernels add the same numbers in another order, and floating-point rounding then changes the last bit. That matters only at a near-tie. On the desk, 16 greedy questions gave the same answers alone twice, but 14 of 16 changed when sent together or among 64. Only 14 of 3,601 tokens were chosen differently, each at a tie or one or two bf16 steps (0.125 or 0.25) from one, and everything after them differs. vLLM's VLLM_BATCH_INVARIANT=1 made all five runs identical, at 3.3 times the time per token at 1 user and 1.9 times at 64.
4. QUESTIONS:
   - "a GPU splits each sum into pieces chosen for the shape of the whole batch": why does the kernel choose a different split for a different batch size? Is that for speed, and is this why invariance costs speed?
   - "Why the mode costs 3.3 times even at 1 user, where the batch never changes, was not measured": so the fix is far worse than the sampler's 1%. Is that inherent, or just this release's kernels? Thinking Machines' result is reported without a cost.
   - "or alone on a machine with nothing else running and the engine in the same state": would the same answers come back on a different GPU model, or on another vLLM version, with batch invariance on? ("reproducible is not the same as identical to another program" hints no.)
5. MISCONCEPTION: That batch-invariant mode makes answers identical across machines, versions or engines. Or, the other way, that the default mode's answers are wrong (which the page addresses).
6. FOLLOW: 3. The core idea (order of addition, near-tie) is clear. But the bf16 spacing line, the switch from static to changing batches, and the three-run table with first differences and a cross-run disagreement count (11 of 16) need rereading.

## Summary for later

1. LOST AT: None.
2. UNEXPLAINED: Nothing new. Two small mismatches with the sections. The order line lists "banned words, custom processors" but not the thinking budget and min_tokens from section 5's aside. Section 2 calls the sampler "the edits and cuts of sections 3 to 6", while the summary's order puts the mask (6) first.
3. EXPLAIN BACK: The model outputs 152,064 scores. Softmax makes them probabilities, and the sampler runs in a fixed order to choose one token: the grammar mask, bias, penalties, temperature, min-p, top-k and top-p, then the draw. Stop conditions are checked on tokens in the engine and on text in the front end. Detokenization sends only complete characters. The puzzle's three cases are explained by the seed, by the batch's order of addition at near-ties, and by the grammar mask.
4. QUESTIONS:
   - "What is still broken. ... section 9 showed that the batch changes the bits": if batching costs correctness at near-ties and invariance costs 3.3 times, will lesson 3 say whether real services turn it on?
   - "the whole sampler costs under 1% of a step": does that still hold with a large batch of constrained requests, where masks are filled on the CPU?
5. MISCONCEPTION: That greedy plus a seed is enough for reproducibility.
6. FOLLOW: 5

## Where a newcomer is most likely to give up

1. Section 6, the mask walk and its cost paragraph: three library names and a fallback rule, token notation (",\n, ␣), whitespace counts, then a cost paragraph with four caveats and a 64-user number that is "not comparable" with section 5's. The clear idea (the mask removes invalid tokens; the model writes what it wanted) gets lost.
2. Section 9, the bf16 spacing line ("8 significant bits ... 16 ÷ 2^7") together with the batch that now changes at every step (lesson 0 taught only a fixed static batch) and "pieces chosen for the shape of the whole batch", given with no mechanism. The reader has to accept three new things at once to reach the punchline.
3. Section 5, "Reading the table" and the order paragraph: two kinds of column, the gap to 3,533 tokens/s, lesson 0's 2.5 against 1.9, then a commutation argument. All of this pulls away from the penalties, which are the point. (Also the 0.04 against 0.05 ms mismatch.)

## The single change that would help most

Move the measurement-provenance and caveat paragraphs into closed asides so the main line carries only the idea and its measured effect. That means section 1's "Where these numbers come from", section 5's "Reading the table", the library fallbacks and the four "not comparable / not traced / not measured" caveats in section 6, and the cross-run details in section 9. Then add one sentence in section 9 on why a GPU kernel adds in a different order for a different batch shape (it picks its splitting of the sum to fit the matrix's size), and say that the 8 bits include the leading bit.
