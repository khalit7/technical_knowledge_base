# Cold read, lesson 2 (text_v3): Sampling, constraints and the end of a decode step

Reader: ML engineer who has read only hw0, inf0 and inf1 (summaries). Asides judged after the main line.

## Where we are (opening, puzzle, core ideas)

1. LOST AT: None in the main line. Closest: "With the setting that always takes the most likely token, it wrote the same 16 answers twice when each question was sent alone, but 14 of the 16 changed when the same questions were sent among 48 others." Which 16 questions, and what "sent among 48 others" means mechanically, is only explained in section 9. That is fine for a puzzle, but at this point the reader cannot tell whether "changed" means a wrong answer or a reworded one.
2. UNEXPLAINED: "the model maker's recommended settings for drawing tokens" (what settings? named only in sections 3 to 5); "16 questions" (source not given until section 9); "FlashAttention 2"; "src/runs/l2_desk.json and l2_det.json" (file paths, harmless); "Advanced and Sampler lab tabs"; the opening figure "The end of one decode step" (boxes in vLLM's order, numbered by section, which the reader cannot yet read since none of the boxes has been taught).
3. EXPLAIN BACK: The desk (the 7B in bf16 on vLLM on one RTX 5090) does a prefill and then one decode pass per answer token; each pass ends with "the next token", and this lesson is about how that token is chosen and what the server does to it afterwards. Three puzzles: random draws give different answers unless a seed is fixed; "always the most likely token" gives the same answers alone but different ones when sent with other questions; and a JSON request comes back wrapped in a Markdown fence unless a JSON schema is given. Nine core ideas will answer them.
4. QUESTIONS:
   - "14 of the 16 changed when the same questions were sent among 48 others": if greedy is a deterministic argmax, how can anything else in the server change my answer? (Answered in section 9; at this point it is the hook.)
   - "the same weights, given a JSON schema ... wrote clean JSON": is the schema put into the prompt, or does the server do something else? (Answered in section 6.)
   - "Asked three times with the model maker's recommended settings": what are those settings, and does an API user get them by default? (Answered in section 5.)
5. MISCONCEPTION: That the 14 changed greedy answers are errors or a bug (the lesson later says they are equally valid).
6. FOLLOW: 4

## 1 Logits and softmax

1. LOST AT: None in the main line. In the aside, "the two programs add up the same numbers in a different order and round differently along the way (section 9 shows how)" is a forward reference the reader must take on trust, but it is flagged as such.
2. UNEXPLAINED: "a size GPU matrix programs divide evenly into tiles" ("tiles" is not defined anywhere I know of; I can guess); "lm_head"; "revision a09a354"; "published.json", "numbers.json" (source files); "logits in float32" (sources: the HF run keeps logits in float32, but whether the desk does is not said, and it matters in section 9). Figure: "The last row is every other row of the vocabulary together" is clear.
3. EXPLAIN BACK: A forward pass ends with the output layer multiplying the last position's 3,584-number hidden vector by a 152,064 x 3,584 matrix, giving one logit per vocabulary row (151,665 real tokens and 399 spare rows nobody ever produces). Softmax, p_i = exp(z_i) / sum exp(z_j), turns them into probabilities; only differences between logits matter, since a difference of 1.0 is a factor of e. At token 146 of the polar-bear answer, "Compact" (19.25) gets 30.4% and "Small" (18.25) 11.2%; the tokens outside the top 20 share 11.6%. Log-probabilities, what APIs call logprobs, are logits minus the log of the sum. Most steps are far more certain than this one.
4. QUESTIONS:
   - "Over the whole polar-bear answer their logits stay between -5.5 and 6.5, against top scores of 18.1 to 42.3": these spare rows still get a probability; at a high temperature (section 3) could one be drawn, and what text would it produce?
   - "the two programs agree on the most likely token at 354 of the 359 positions": so for 5 positions HF's greedy answer would differ from the desk's; which one is "the model's" answer? (Section 9 partly answers.)
   - "The model never outputs a token": the output layer is 7.7% of each step's read (aside); is it ever worth skipping or shrinking it for speed?
5. MISCONCEPTION: "Only differences between logits matter" read as "the scale of logits does not matter either": adding a constant changes nothing, but multiplying them does (that is temperature, section 3). A second one: reading 30.4% as the model's confidence that "Compact" is the correct word.
6. FOLLOW: 5

## 2 Greedy decoding and sampling

1. LOST AT: Main line: "Everything between the logits and the chosen token is called the sampler: this section's draw and, before it, the mask, edits and cuts of sections 3 to 6 (the mask runs first; section 5 gives the order)." Three undefined things ("mask", "edits", "cuts") and an order the reader cannot yet use; I can read past it, but it is a list of unknowns. Also "a seed repeats an answer only with the same other requests sharing its pass, the same machine and the same software version, section 9": a surprising claim whose reason is deferred. In the aside: "the maths that makes this the same as drawing from the softmax is in Advanced A8": why adding Gumbel noise and taking the max equals sampling is not given on this tab.
2. UNEXPLAINED: "the mask, edits and cuts"; "top-k and top-p (two cuts of the unlikely tokens) ... (0.7, 20 and 0.8)" (forward references); "beam search" (one clause, then Advanced A1); "best-of-n, majority vote: Test-time compute and reasoning" (named, not explained); "Advanced A1 and A3"; "token 26", "token 24", "token 39" (counted from 1 within the answer, only stated in Sources). Aside: "Gumbel noise", "FlashInfer", "logprobs_mode", "hash". Figure: "a small generator in JavaScript, not vLLM's" fine.
3. EXPLAIN BACK: Greedy decoding takes the argmax every step (temperature 0 means greedy); sampling draws a token at random with its probability, by laying the tokens along 0 to 1 by probability and picking where a uniform random number lands; a seed fixes the random numbers so the same draws repeat. On the desk, three unseeded samples gave three different answers, diverging at tokens 24 to 39, and three seeded ones gave one answer. Greedy gives the most likely token each step, not the most likely text; search methods (greedy, beam) are deterministic, sampling is random; use greedy for extraction and measurements, sampling for open-ended text or when several answers are wanted.
4. QUESTIONS:
   - "vLLM uses the fused sampler only when some request in the batch ... asks for top-k or top-p, none is greedy, none has a seed": so one other user's seeded or greedy request switches my request's sampling method? Does that change my draws or my speed?
   - "always taking the top token tends to repeat itself": why does the argmax loop? The reason is only in Advanced.
   - "the most probable text tends to be bland and repetitive": why would the most probable sequence be bland? Stated, not explained.
5. MISCONCEPTION: That a seed makes a sampled answer reproducible anywhere, any time (the parenthesis limits it, but it is easy to miss); or that the seeded answer is "closer to greedy" because it is fixed.
6. FOLLOW: 4

## 3 Temperature

1. LOST AT: None.
2. UNEXPLAINED: "divides each request's logits by its own T in place" ("in place" is fine for a PyTorch user); "_temperature_kernel in v1/worker/gpu/sample/gumbel.py" (code path); "pass@1", "pass@100" (defined in the aside); figure: "the top 8 tokens, the rest of the top 20, and the other 152,044 rows" clear.
3. EXPLAIN BACK: Temperature divides every logit by T before softmax; T below 1 widens the gaps so the top tokens gain, above 1 narrows them so the tail gains, and T 0 is defined as the argmax. At token 146, "Compact" has 71% at T 0.5 and 2.6% at T 2, while the 152,044 tail tokens go from 0.14% to 83.5%, because many tiny probabilities add up. So a high temperature mostly adds noise, which is why it is paired with cuts. vLLM divides on the GPU and skips requests at T 0 or 1.
4. QUESTIONS:
   - "T = 1 is the model's own distribution": why does the model maker recommend 0.7 rather than the model's own distribution? Is T 1 "too flat" because of how the model was trained?
   - "That is why temperature is almost always paired with the cuts of the next section": if the cuts remove the tail anyway, what is temperature still doing inside the kept set?
   - "OpenAI's Codex paper ... pass@1 the best temperature was 0.2, pass@100 it was 0.8": why does more sampling want more diversity? (Given in one clause: "a hundred should differ".)
5. MISCONCEPTION: That temperature can change which token is ranked first (it never changes the order, only the gaps).
6. FOLLOW: 5

## 4 Truncation: top-k, top-p and min-p

1. LOST AT: None in the main line; the table needs care (each column is one rule applied alone at the given T, which is said only in the paragraph after it: "The 7B's own settings combine two rules"). Aside: "a Triton kernel ... narrows down a threshold by a pivot search" is explained in a clause.
2. UNEXPLAINED: "llama.cpp ... applies temperature last, so its cuts see T 1" (clear, but "Advanced A2" holds the count); "the dispute over min-p's evaluation" (named, content only in Advanced); "top-p keeps the token that crosses p" (only in Sources); figure: "Across: tokens kept, log scale" fine.
3. EXPLAIN BACK: Truncation keeps only some tokens, sets the rest to minus infinity and renormalises. Top-k keeps a fixed number, top-p the smallest top set reaching probability p, min-p every token with at least min_p times the top token's probability. At a confident step top-p and min-p keep one token while top-k still lets 19 in; at high temperature top-p keeps thousands (14,959 at T 1.5, p 0.95) while min-p stays small (26 at T 2). vLLM applies temperature, then min-p, then top-k, then top-p, so every cut sees the tempered distribution.
4. QUESTIONS:
   - "llama.cpp ... by default, applies temperature last": which order is better, and why did vLLM choose its order? The page says the order differs, not why.
   - "The 7B's own settings combine two rules (top-k 20, then top-p 0.8 ...)": how should I choose between top-p and min-p for my service; is min-p simply better?
   - "Top-k keeps 20 whatever the step": with 19 tokens sharing 5% at token 75, does that actually produce bad text in practice, or is 5% spread over 19 harmless?
5. MISCONCEPTION: Reading top-p 0.8 as "keep tokens with probability above 0.8", or min-p 0.1 as "keep tokens above 10% of the total" (the page warns about the second); also assuming each rule keeps a roughly fixed number of tokens whatever the temperature.
6. FOLLOW: 4

## 5 Logit processors and repetition penalties

1. LOST AT: Main line: the cost table, "64 users: ms per token 18.11" next to "64 users: tokens/s 3,191". 3,191 tokens a second is 0.31 ms per token, so "18.11 ms per token" only makes sense as the gap between one request's tokens (TPOT), which the aside says ("Milliseconds per token is the gap between a request's tokens after its first one"), not the main line. Calling it TPOT in the header would close this.
2. UNEXPLAINED: "CTRL paper"; "--generation-config vllm"; "generation_config.json" (explained in the sentence); "the unrounded medians, 18.264 and 18.306"; "18.11" against lesson 1's 64-user numbers (the reader knows TPOT p99 19.5 at 64 users from inf1, so it fits, but why 64 users take 1.9 times one user is not explained beyond the aside); aside: "bad_words", "custom processors", "thinking budget", "reasoning models" (defined in clauses); "closed loop" is known from inf0.
3. EXPLAIN BACK: Logit processors edit the logits before temperature and truncation: logit bias adds a fixed amount to chosen tokens, the repetition penalty divides positive logits (multiplies negative ones) of every token already in the prompt or answer, and frequency and presence penalties subtract per use or once. At token 150 the right word " Polar" is a repeat, and the 7B's own 1.05 penalty already subtracts 1.28 from its logit and flips greedy to " Their"; so penalties push the model off correct repeats. The 7B's recommended settings live in generation_config.json, which the desk ignores on purpose. The whole sampler costs under 1% of a decode step, and vLLM runs mask, bias, penalties, then temperature and the cuts in a fixed order.
4. QUESTIONS:
   - "The bigger the logit, the more a repetition penalty subtracts, because it divides." Section 1 said adding a constant to all logits changes nothing, so the absolute size of a logit is arbitrary; yet the repetition penalty's effect depends on it. Is the repetition penalty's strength therefore arbitrary across models? The page does not reconcile the two.
   - "divides the logit of every token already in the prompt or the answer by r": once per token, or once per occurrence? A token used five times: divided once or five times?
   - "In vLLM both count only the answer's tokens; the repetition penalty also counts the prompt's" (aside): why the difference? And if the 7B's own 1.05 harms a near-tie like this, why does Qwen ship it?
5. MISCONCEPTION: That a penalty applies to words: " Polar" and "Polar" (and "polar") are different tokens, so a repeat in another form is not penalised. Also, that "64 users: 18.11 ms per token" means the server makes one token every 18 ms.
6. FOLLOW: 4

## 6 Constrained decoding

1. LOST AT: Main line: "On the desk a schema made no difference beyond the spread between repeats: 9.715 against 9.719 ms per output token at 1 user, 11.89 against 11.81 ms at 64 users." Two problems: which number is with the schema is not said, and 11.8 ms at 64 users contradicts section 5's 18.1 ms at 64 users on the same desk. The reason (a different run, short JSON answers) is in the aside "The cost run's caveats", so it is given, but only there.
2. UNEXPLAINED: "{\n" (the escape notation for a newline is guessable); "4 ways to start name, 3 for age" (what the 3 are is only implied by the aside's list for name); "<|im_end|>" (defined in a clause); "147,124"; "Compiling the schema into a grammar took 6.7 ms, and it did not delay the first request" (why not: aside says not traced, background thread); aside: "xgrammar", "llguidance", "outlines", "pushdown automaton" (defined), "stack", "context-free grammar" (At scale aside, not defined); figure: "Allowed per step / First step: without and with the mask".
3. EXPLAIN BACK: A JSON schema is compiled into a grammar that tracks where the text so far stands; before each token, every token whose characters could not lead to a valid completion gets minus infinity (a bitmask over the vocabulary). On the desk the unconstrained model put 99.71% on a Markdown fence; with the schema only 7 opening-brace tokens were allowed at the first step, the renormalised {\n was taken, and the model then wrote the same object as before, now valid. The number of allowed tokens swings from 1 to 147,124 per step depending on where in the JSON the text is. Filling the mask took microseconds on the CPU and made no measurable difference to time per token. The mask guarantees the form, not the facts.
4. QUESTIONS:
   - "without a schema starts with ``` at 99.71%": why is the model so sure about a fence; was it trained to answer in Markdown? Stated, not explained.
   - "the grammar allows 7 tokens at the first step ... Those 7 held about 0.0035% of the model's probability": at the next steps, can the mask force the model into text it would never write, for instance when the field order differs? (The aside answers in one sentence: worse text, quality in Advanced.)
   - "vLLM's engine loop fills them on the CPU after the GPU's forward pass has been launched" (aside): at hundreds of users with large schemas, does the CPU become the bottleneck? "larger schemas were not measured."
5. MISCONCEPTION: That the schema is sent to the model as part of the prompt (the page denies this once, in a single sentence); or that renormalising a 0.0035% choice means the whole answer is "forced" and low quality.
6. FOLLOW: 4

## 7 Stop conditions

1. LOST AT: None.
2. UNEXPLAINED: "stop_reason" vs "finish_reason" (both explained); "check_stop in v1/core/sched/utils.py" (code path); "include_stop_str_in_output" (meaning clear from the table); figure: "Engine checks ... in blue; the text check ... in orange" fine.
3. EXPLAIN BACK: An answer ends on the end token, a stop token id, a stop string or max_tokens; finish_reason says "stop" for the first three and "length" for the cap, and stop_reason says which string or id matched. The end token, stop ids and the cap are checked on tokens by the engine's scheduler after every step, which frees the request's place and KV cache at once; stop strings are found by the front end in the decoded text, which may let the engine run a step or more too far, the extra tokens being thrown away. A stop string can match inside a token, so the text is cut at the string, not at a token boundary. min_tokens blocks the end token and stop ids until the answer is long enough.
4. QUESTIONS:
   - "the front end ... searches the new text": why is detokenization done in a separate front-end process rather than in the engine, given it costs the engine wasted steps?
   - "stop_token_ids": [18241] (the token " fur")": the answer earlier wrote "Thick Fur and Underfur"; why did that not stop it? (Presumably different tokens, " Fur" and "fur" inside "Underfur", but the page does not say; it would reinforce "tokens, not words".)
   - "stop": ["Arctic"]: the prompt itself contains "Arctic"; is the stop string ever checked against the prompt? (The 15-token result implies not, but it is not stated.)
5. MISCONCEPTION: That finish_reason "stop" means the model chose to end (the page corrects it); or that the stop id token is not counted (it is counted, not sent).
6. FOLLOW: 5

## 8 Incremental detokenization

1. LOST AT: None in the main line; the reader may pause at "the screen redraws the bear as a polar bear once they have arrived", which depends on how a client renders emoji sequences (joiner and "style mark"), not explained, but the point is clear.
2. UNEXPLAINED: "style mark" (a variation selector, not named); "invisible joiner" (named only); "DecodeStream", "FastIncrementalDetokenizer" (named code); "stop_buffer_length"; "bytes in hexadecimal" (known).
3. EXPLAIN BACK: The 7B's tokens are byte sequences, and UTF-8 characters are 1 to 4 bytes, so a token can end in the middle of a character; decoded alone it gives a replacement character. The incremental decoder sends nothing until a character's bytes are complete, so the bear emoji appears only at the third token. With a stop string, the front end also holds back the last (longest stop string length minus 1) characters until it knows they do not start the stop string. Decoding every token alone gives broken text; re-decoding the whole answer each time is right but grows in cost; the incremental decoder keeps a small window.
4. QUESTIONS:
   - "returns nothing for it and for the next token": does the client receive an empty event for those tokens, or nothing? If nothing, the ITL measured at the client (lesson 1) shows a gap twice or three times as long; does that pollute ITL numbers?
   - "it keeps back (the longest stop string's length - 1) characters, 5 for "Arctic"": does this hold-back delay the first visible text, and does it change what a client measures as TTFT?
   - "Decoding the whole answer every time ... costs more as the answer grows": how much, relative to lesson 0's 0.06 ms per token?
5. MISCONCEPTION: That one token is one character or one word, or that held-back bytes are lost.
6. FOLLOW: 4

## 9 Batch invariance

1. LOST AT: Main line, two places. First: "lesson 1 (section 6) showed new prompts joining a step of 64 answers, and lesson 3 teaches how an engine does it": the lesson 1 summary I have says nothing about prompts joining a step, so I cannot recall it; the claim "on a busy server the same request almost never meets the same batch twice" stands on its own, though. Second, and harder: "their log-probabilities were equal in 25 cases and 0.125 or 0.25 apart in the other 16. Those are one and two bf16 steps at these scores". The bf16 steps were explained for numbers between 16 and 64 (the logits), but these are log-probabilities (near 0 or below). The reader must recall from section 1 that a difference of log-probabilities equals the difference of logits, and assume the logits are rounded to bf16 (section 1's sources said the HF logits were float32). The bridge is missing. Also "the same split of long prompts into chunks, chunked prefill, lesson 1": chunked prefill is not in the lesson 1 summary I have.
2. UNEXPLAINED: "bf16 keeps 8 significant bits: 7 stored and a leading 1 that is implied" ("significant bits" and the implied leading bit are explained only at this level; bf16 was "a 16-bit format, 2 bytes"); "Thinking Machines" (who they are, not said); "one core adds each whole sum, for others each long sum is split across several cores" ("core": an SM? a tensor core?); "tile by tile"; "VLLM_BATCH_INVARIANT=1"; "chunked prefill"; "normalisation and attention" (in the At scale aside: which kernels); "Qwen3-235B-A22B"; aside: "22 at every batch size tried" (why exactly 22 each time); figure: "Before: vLLM default / After: VLLM_BATCH_INVARIANT=1".
3. EXPLAIN BACK: The same 16 greedy questions gave identical answers when sent alone twice, but 13 or 14 of 16 changed when sent together or among 64, at 0.4% of tokens, always where the top two tokens were tied or within one or two bf16 steps. The cause is that floating-point addition rounds at each step, and the GPU's matrix-product programs split their sums differently depending on the batch size, so the last bit of a score depends on the batch; at a near-tie that bit decides the argmax. Batch-invariant kernels add in a fixed order regardless of batch, and in vLLM made all 16 answers identical across five runs, at 3.3 times the time per token at 1 user and 1.9 times at 64. Reproducibility holds only on the same machine and software version, and a seed alone does not fix sampled answers on a busy server.
4. QUESTIONS:
   - "A GPU's matrix-product program picks how to divide the work by the size of the batch": why? The performance reason (presumably to keep all SMs busy when the batch is small) is not given.
   - "The same batch, run twice, gives the same bits" next to "Among 64 at once, again: 13 of 16": if the same batch gives the same bits, why do the two runs among 64 differ? (The aside answers: the batch changes step by step with arrivals and departures; the main line leaves it open.)
   - "31.9 ms per output token at 1 user instead of 9.72 (3.3 times)": should a production service turn this on, for evaluations or RL training data? And does it hold across several GPUs serving one model? (Not addressed; the price is stated, when to pay it is not.)
5. MISCONCEPTION: That the GPU is randomly nondeterministic (the page corrects it), or that batch-invariant answers are the "true" answers that other modes get wrong (the page says reproducible is not identical to another program, but a newcomer may still think the invariant mode is more correct).
6. FOLLOW: 3

## Summary for later (and the recurring picture)

1. LOST AT: "Next: lesson 3, Batching: from one user to hundreds: why serving 64 users costs barely more than serving one": lesson 0 said 64 users take 2.5 times one, and this lesson measured 1.9 times one user's time per token at 64 users. "Barely more" reads as a contradiction unless it means per token produced; the reader will stop and check.
2. UNEXPLAINED: In the order formula, "banned words, custom processors -> thinking budget" (only in a section 5 aside, so a reader who skipped asides meets them here); "the course world's canonical request"; "vllm.one.*".
3. EXPLAIN BACK: The model outputs 152,064 scores; the sampler (grammar mask, bias, penalties, temperature, min-p, top-k, top-p, draw) turns them into one token in a fixed order, at under 1% of a step; the engine checks token stops and the front end decodes text incrementally and checks stop strings. Greedy answers depend on the batch through floating-point ordering, fixable with batch-invariant kernels at a cost. The puzzle table maps each of the three opening observations to its section.
4. QUESTIONS:
   - "1 to 147,124 of 152,064 tokens allowed per step, 0.5 to 12.7 us per step on a CPU" : is the mask the only CPU work per token, and what else on the CPU sits in each step?
   - "Logit processor ... the sampler's first stage, before temperature and the cuts" (term table) vs the order "logits -> grammar mask -> bias": is the grammar mask a logit processor or a separate stage? Section 5 calls it "the strongest processor of all"; the table puts it before.
5. MISCONCEPTION: That the order shown is universal (it is vLLM 0.35.0's; llama.cpp differs).
6. FOLLOW: 4

## The three places most likely to make a newcomer give up

1. Section 9, the bf16 paragraph and the "one and two bf16 steps" claim: bf16 precision is taught for numbers between 16 and 64, then applied to gaps between log-probabilities without saying that those gaps are gaps between bf16 logits; plus two references to lesson 1 content (prompts joining a step of 64, chunked prefill) that the lesson 1 summary does not contain, and no reason why a kernel splits its sums by batch size.
2. Section 6's cost paragraph: "9.715 against 9.719 ... 11.89 against 11.81 ms at 64 users", with no "with/without" order, and a 64-user time that contradicts section 5's 18.1 ms on the same desk unless the reader opens the caveats aside.
3. Section 5's middle: the cost table labelled "ms per token" next to "tokens/s" (18.11 ms per token against 3,191 tokens a second) with the reconciliation only in an aside, followed by the order paragraph about bias and penalties not commuting, and the unresolved tension that the repetition penalty depends on absolute logits that section 1 called arbitrary.

## The single change that would help most

Make section 9's main line self-contained: one sentence saying that a gap between log-probabilities is the gap between the logits (section 1), which are bf16 numbers between 16 and 64 here, so 0.125 and 0.25 are one and two representable steps apart; one clause on why a matrix-product program splits its sums by batch size (to keep every SM busy when the batch is small); and replace "lesson 1 (section 6)" and "chunked prefill, lesson 1" with a self-contained clause (or a forward pointer to lesson 3). That turns the lesson's hardest section, which answers its headline puzzle, from "trust me" into a chain the reader can follow.
