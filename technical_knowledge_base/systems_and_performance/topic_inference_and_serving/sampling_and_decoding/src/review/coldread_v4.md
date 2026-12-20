# Cold read, lesson 2 (text_v4): Sampling, structured output and the end of a step

I read it as the learner described: I know PyTorch training, cross-entropy, softmax as a layer, the transformer from zero, and only what summ/hw0.txt, summ/inf0.txt and summ/inf1.txt say.

---

## Where we are, the puzzle, the setup and the core-idea list (before section 1)

1. **LOST AT:** Nowhere in the recap, which only repeats lessons 0 and 1. The first stumble is in the setup paragraph (main line): "the distributions of two small models (Qwen2.5-0.5B-Instruct and GPT-2 small) from this page's earlier version are in the Advanced and Sampler lab tabs." I have never seen an earlier version of this page, so "this page's earlier version" means nothing to me. It is a small stumble, not a stop. Also in that paragraph: "Random draws: the 7B's own settings for the draw, from its configuration file (sections 3 and 4), without its penalty on repeats (section 5)". I can't tell yet what those settings are or why the penalty was left out. That is fine as a forward reference, but this paragraph is a dense wall of setup before any teaching.
2. **UNEXPLAINED:** "this page's earlier version"; "Advanced and Sampler lab tabs" (named, not described); "src/runs/l2_desk.json and l2_det.json" (file names a reader cannot use); "FlashAttention 2" (glossed as "its attention program", which is enough); "the model maker's recommended settings for drawing tokens at random" (forward to sections 3 to 5). Figure: "The end of one decode step" says "Each box is one of this lesson's core ideas and carries its section's number", but the text never says what the boxes are or what the arrows into them carry. "batching many users into one pass is lesson 3" is fine.
3. **EXPLAIN BACK:** Lessons 0 and 1 showed that each decode pass ends with "the next token", but not how that token is chosen. The desk shows three puzzles. First, random draws give different answers, and a fixed seed gives the same answer every time. Second, "always the most likely token" gives the same 16 answers when each question is sent alone, but 14 of 16 change when the same questions are sent with 48 others. Third, a JSON request comes back wrapped in a Markdown code fence, while a JSON schema gives clean JSON. The lesson promises to explain how scores become a token, why these happen, and how to force a format. It lists nine core ideas.
4. **QUESTIONS:**
   - "14 of the 16 changed when the same questions were sent among 48 others": If the GPU does the same arithmetic, how can the most likely token depend on other people's questions? (The page promises section 9, which is fine.)
   - "it began its answer with three backticks": Why does a model trained to chat do this? Is the model "wrong", or did the prompt just not ask clearly enough?
   - "the model maker's recommended settings": Who chooses these settings, and does the server use them automatically?
5. **MISCONCEPTION:** The puzzle line "The changed answers are not wrong" will not stop some readers from thinking the GPU is nondeterministic or "noisy" at temperature 0, the way dropout or random seeds in training are.
6. **FOLLOW:** 4

---

## 1. Logits and softmax: what does the model actually output?

1. **LOST AT:** None in the main line. The softmax and logit definitions are familiar from training. The first slight snag is "152,064 is 1,188 × 128, a size GPU matrix programs divide evenly into tiles": "tiles" is new. I can guess it, and it doesn't block the main point.
2. **UNEXPLAINED:**
   - "every row of its vocabulary table": the "vocabulary table" is named before I am told that the output layer is that table.
   - "tiles"
   - "lm_head", "checkpoint" (in the code note; minor)
   - "revision a09a354" (sources)
   - "max_logprobs" (explained in the aside)
   - Figure element: the caption says "the 12 highest of 152,064 logits" and "The last row is every other row of the vocabulary together". But the text's tail figure is "the 152,044 rows outside the top 20 share 11.6%". Does the figure's last row hold 152,052 rows (everything outside the 12 shown) or 152,044? The 8 tokens ranked 13 to 20 are not accounted for.
3. **EXPLAIN BACK:** A forward pass ends with one score (logit) per row of the output layer: 152,064 for the 7B, of which 399 are spare rows that are never chosen. Softmax turns the scores into probabilities. Only differences between logits matter: a gap of 1.0 makes one token e times as likely. At token 146 of the polar-bear answer, "Compact" has logit 19.25 and 30.4%, "Small" has 11.2%, and the rest of the vocabulary outside the top 20 shares 11.6%. The model outputs scores, not a token; rules outside the model pick the token. Log-probabilities, which APIs return as logprobs, are logit minus log of the sum.
4. **QUESTIONS:**
   - "it multiplies the last position's hidden vector": Only the last position? In prefill, are logits computed for all 512 prompt positions and thrown away, or only for the last one?
   - "the two programs agree on the most likely token at 354 of the 359 positions" (aside): If they disagree at 5 positions, which one is the "true" model? Why does the lesson treat the Hugging Face numbers as the truth for sections 1 to 5, when the desk is what actually served the answer?
   - "p = torch.softmax(z.float(), dim=-1)": Why convert to float32 before the softmax? Does the desk do the same? Section 9 later says yes, but nothing here explains why.
5. **MISCONCEPTION:** "Spare rows" might be mistaken for padding tokens, or for something the model could output by accident. The page does rule out the padding confusion.
6. **FOLLOW:** 5

---

## 2. Greedy decoding and sampling: who picks the token?

1. **LOST AT:** Main line: "Sampling for open-ended text, where always taking the top token tends to repeat itself (once a phrase repeats, each repetition makes the next more likely, a loop Holtzman et al. show in their Figure 4...)". I am told that repeating makes the next repeat more likely, but not why. I can't see Figure 4, so I have to accept it on trust. Everything else in the main line follows.
2. **UNEXPLAINED:**
   - "Holtzman et al. ... Figure 4" (not shown)
   - "beam search" (one-clause gloss, detail sent to Advanced A1)
   - "best-of-n, majority vote: Test-time compute and reasoning" (a page I have not read)
   - "Advanced A1 and A3"
   - Aside: "Advanced A8", "FlashInfer", "logprobs_mode", "processed log-probabilities"
   - In the measured paragraph, "its token 26", "token 24", "token 39": counted from 1 of the answer. That is stated only in the sources line.
3. **EXPLAIN BACK:** Greedy decoding takes the argmax at every step; temperature 0 means greedy. Sampling draws a token at random with its probability: think of a ruler from 0 to 1 cut into stretches as long as each token's probability, and a uniform random number picks a stretch. A seed fixes those random numbers, so the same seed repeats the answer. On the desk, three unseeded requests gave three answers that differ from greedy at tokens 24, 26 and 39. Three requests with seed 1234 gave one answer. Search decoders (greedy, beam) look for likely sequences; sampling decoders draw from a reshaped distribution. Greedy picks the best token at each step, which is not the same as the most likely whole text.
4. **QUESTIONS:**
   - "a token outside the top 20 11.6% of the time": At T 1, roughly one draw in nine at this step lands in the tail. Do those tail tokens make sense, or does the answer derail? Section 3 says that at T 2 they almost always make no sense, but says nothing for T 1.
   - "a seed repeats an answer only with the same other requests sharing its pass, the same machine and the same software version, section 9": Does that mean a seed is useless on a shared production server?
   - "Chat models rarely use it: the most probable text tends to be bland and repetitive": If the most probable text is bad, why is greedy recommended for extraction and short facts? Where is the line?
5. **MISCONCEPTION:** That a seed alone guarantees the same answer on any server. The parenthesis warns against it, but in passing.
6. **FOLLOW:** 4

---

## 3. Temperature: how adventurous is the draw?

1. **LOST AT:** None.
2. **UNEXPLAINED:**
   - "_temperature_kernel in v1/worker/gpu/sample/gumbel.py" (code path, noise for a learner)
   - "pass@1", "pass@100" (glossed in the aside; fine)
   - "DeepSeek-R1's card" (what a model card is, minor)
3. **EXPLAIN BACK:** Temperature divides every logit by T before softmax. Below 1 the gaps grow and the top tokens take more probability; above 1 the gaps shrink and the tail takes more; T 0 is defined as greedy. At token 146 the 152,044 tail tokens hold 0.14% at T 0.5, 11.6% at T 1 and 83.5% at T 2. Each tail token stays tiny, but there are so many of them that together they dominate. Higher temperature is not "creativity" but more weight on every unlikely token, so it is paired with cuts.
4. **QUESTIONS:**
   - "T = 1 is the model's own distribution": Is the model trained so that T 1 is calibrated? Why do model makers then recommend 0.7 instead of 1?
   - "At token 146, over all 152,064 rows": Most steps have a top token above 99%. Does T 0.7 change anything at those steps, or only at the uncertain ones like 146?
   - "skips requests at T 0 or 1": Does a very small T such as 0.01 behave exactly like greedy, or can it still draw a different token?
5. **MISCONCEPTION:** That temperature changes the model's knowledge or reasoning, when it only reshapes a fixed distribution at each step.
6. **FOLLOW:** 5

---

## 4. Truncation: top-k, top-p and min-p

1. **LOST AT:** None in the main line. The table needs care: the note "Each column is one rule applied alone" is essential, and it comes just before the table, which helps. A slight pause at "top-k first, then top-p on the probabilities of what top-k kept, renormalised over those tokens": I have to work out that this is a different number from top-p applied alone.
2. **UNEXPLAINED:**
   - "Advanced A2"
   - "llama.cpp ... lesson 9" (glossed; fine)
   - "apply_sampling_params in v1/worker/gpu/sample/sampler.py" (noise)
   - Aside: "Triton", "pivot search" (glossed)
   - Figure: "Across: tokens kept, log scale" is clear. The four temperature buttons (T 0.7 to T 2) and the two token tabs are clear.
3. **EXPLAIN BACK:** Truncation keeps some tokens, sets the others to minus infinity, and renormalises. Top-k keeps a fixed count, top-p the smallest top set reaching probability p, and min-p every token with at least min_p times the top token's probability. Top-k ignores the shape of the distribution: it keeps 20 even at a 95% step. Top-p adapts, but at high temperature it can keep tens of thousands of tokens. Min-p stays small at any temperature. vLLM applies temperature first, then min-p, then top-k and top-p; llama.cpp by default applies temperature last, so its cuts see T 1.
4. **QUESTIONS:**
   - "Every cut is therefore made on the distribution after temperature; llama.cpp ... applies temperature last": Which order is better, and why did vLLM choose its order? The page says the order matters but not which order a user should want.
   - "The 7B's own settings combine two rules (top-k 20, then top-p 0.8 ...)": Why would a model maker combine two cuts? What does top-k add once top-p is there?
   - "min-p 0.1 keeps 12": If min-p behaves so well at every temperature, why do the 7B's makers not use it? Is there a downside? (The aside mentions a "dispute over min-p's evaluation", but only in Advanced.)
5. **MISCONCEPTION:** That top-p 0.8 at T 0.7 means the same as top-p 0.8 in another engine. Because the order differs, the same numbers keep different sets.
6. **FOLLOW:** 4

---

## 5. Logit processors and repetition penalties: editing the scores

1. **LOST AT:** Main line: "That makes it the one edit here that depends on a logit's absolute size: section 1's rule that only differences between logits matter still holds for the softmax, but adding the same number to every logit before this penalty would change how much it takes off each one." I follow it after rereading, but it raises a doubt the page doesn't settle: what does "1.05" mean if the logits' sizes differ between models? Second stumble, main line: "unless the server is started with --generation-config vllm, as the desk is: then a request that sets nothing gets vLLM's own defaults". I have to stop and work out which settings the earlier runs actually used.
2. **UNEXPLAINED:**
   - "CTRL paper" (named, not needed)
   - "Advanced A4"
   - "--generation-config vllm" (a server flag; its effect is given, fine)
   - "generation_config.json" (glossed)
   - "unrounded medians, 18.264 and 18.306 ms" (fussy but explained)
   - Aside: "banned words", "custom processors", "thinking budget", "reasoning models", "min_tokens" (all glossed)
   - Figure: four buttons; the caption is clear.
3. **EXPLAIN BACK:** Logit processors edit the logits before temperature and the cuts. A logit bias adds a fixed amount. The repetition penalty divides a positive logit by r, or multiplies a negative one, for every token already in the prompt or the answer, counted once. Frequency penalties subtract per use in the answer; presence penalties subtract once. At token 150 the right word " Polar" is a repeat, and the 7B's own 1.05 penalty drops it from 49.3% to 21.3%, so greedy writes " Their". The whole sampler costs under 1% of a decode step: 0.08 ms at 1 user, 0.15 ms at 64. vLLM's order is mask, bias, penalties, then temperature, min-p, top-k and top-p, draw. Bias before the repetition penalty matters, because the penalty scales.
4. **QUESTIONS:**
   - "dividing 26.875 by 1.05 subtracts 1.28 from the logit": Logit sizes vary by model and by step (18 to 42 here). Does the same r = 1.05 hit much harder on a model whose logits run larger? Does that make the setting non-portable?
   - "the sampler is a few small GPU programs over 152,064 numbers per request": The hardware lesson said each eager kernel costs 4.66 µs of CPU to launch. Is the sampler inside the CUDA graph, or does it pay that launch cost? Is that why it costs 0.08 ms?
   - "penalises every token already seen, including the prompt's": Does " Their" also appear in the prompt? I assume it was not penalised, but the table does not say so.
5. **MISCONCEPTION:** That the desk applies the 7B's recommended settings by default. In fact, a desk request that sets nothing gets temperature 1 with no cuts. The page says so, but this is easy to miss.
6. **FOLLOW:** 4

---

## 6. Constrained decoding: how do you force valid JSON?

1. **LOST AT:** Main line: "Where only a fixed piece can come next, the choice is tiny: 7 openings, 4 ways to start name, 3 for age". Why are there 4 ways to start a fixed word? The answer (n, na, nam, name as separate tokens) is only in the aside. A second stumble, main line: "Compiling the schema into a grammar took 6.7 ms, and it did not delay the first request: its first token came no later than the second request's." It is not said whether the grammar is compiled once per schema and reused, so "the second request" is confusing.
2. **UNEXPLAINED:**
   - "{\n" (brace plus newline; readable for a programmer)
   - "4 ways to start name" (answered only in the aside)
   - "<|im_end|>" (glossed)
   - "on one CPU thread": why the CPU, not the GPU, is never said in the main line.
   - "the spread between repeats" (how big? only in the aside)
   - Aside: "xgrammar", "llguidance", "outlines", "pushdown automaton", "stack" (glossed), "structured_outputs"
   - Figure: "Up: tokens allowed, log scale (1 to 152,064)"; the "First step: without and with the mask" tab is clear from the text.
3. **EXPLAIN BACK:** A grammar compiled from a JSON schema keeps a state. Before each token it allows only tokens whose whole string keeps the text completable to valid JSON, and sets every other logit to minus infinity (a bitmask). Without a schema, the extraction prompt starts with a code fence at 99.71%. With the schema, only 7 opening-brace tokens are allowed at the first step; renormalised, "{\n" gets 99.57%, and the model then writes the object it wanted anyway. The number of allowed tokens ranges from 1 to 147,124 per step. Filling the mask takes microseconds on the CPU and made no measurable change to time per token on the desk. A schema guarantees form, not facts.
4. **QUESTIONS:**
   - "Filling the mask took 0.49 to 12.7 µs per step on one CPU thread": Why is the mask filled on the CPU at all, when the logits are on the GPU? Does the GPU wait for it?
   - "Compiling the schema into a grammar took 6.7 ms": Is the compiled grammar cached across requests with the same schema? What happens with a large, complex schema, or a new schema on every request?
   - "A mask that fights the model at many steps ... gives worse text" (aside): How would I know my schema is fighting the model? Should I also put the schema in the prompt? The page says that was "not measured".
5. **MISCONCEPTION:** That the schema is sent to the model, which "understands" it. In fact vLLM never puts it in the prompt; the mask alone forces the form, and the model's fields came from the prompt's wording.
6. **FOLLOW:** 4

---

## 7. Stop conditions: why did the answer end there?

1. **LOST AT:** Main line: "the prompt, "How do polar bears stay warm in Arctic winters?", contains "Arctic" too". The opening quoted the question as "How do polar bears stay warm in the Arctic winter?". Are these the same prompt? I stop to check whether this is a different run. Second stumble, main line: "And the text stops exactly where the condition was met: none of the five ran a token further." Two paragraphs later: "The engine may run a step or more for that request before the message arrives". Did it run further or not? I eventually see that the first sentence is about what was returned, but the two read as contradictory.
2. **UNEXPLAINED:**
   - "stop_reason" (glossed)
   - "include_stop_str_in_output" (its effect is shown in the table)
   - "18241", "49840", "82901" (token ids; fine)
   - "check_stop", "check_stop_strings" (code names)
   - Figure: "Engine checks ... in blue; the text check (stop string) in orange" is clear.
3. **EXPLAIN BACK:** An answer ends on the end token, a stop token id, a stop string, or max_tokens. finish_reason says "stop" for the first three and "length" for the cap, and vLLM's stop_reason says which string or id matched. Token checks happen in the engine's scheduler after each step, which frees the request's batch place and KV cache at once. Stop strings are searched in the generated text (not the prompt) by the front end, which can match inside a token, so the cut keeps " " before "Arctic". The engine may have run extra steps by then; their tokens are thrown away. A stop id is counted as a token but its text is not sent.
4. **QUESTIONS:**
   - "The engine may run a step or more for that request before the message arrives": Why not check stop strings in the engine and avoid the wasted steps? Is the cost of those steps significant under load?
   - "a finish_reason of "stop" can therefore mean a stop string or stop id the request set, not only the model's own end token": Do OpenAI-compatible clients that lack stop_reason have any way to tell these apart?
   - ""Arctic" is not one token": Is the stop-string match case-sensitive? Would "arctic" stop it?
5. **MISCONCEPTION:** That finish_reason "stop" means the model decided it was done.
6. **FOLLOW:** 4

---

## 8. Incremental detokenization: when can a token's text be sent?

1. **LOST AT:** None in the main line. "Token 11162 holds the bytes 20 f0 9f" uses hex bytes without saying they are hex. The figure caption says so, and a programmer copes.
2. **UNEXPLAINED:**
   - "DecodeStream", "FastIncrementalDetokenizer" (named, function clear)
   - "a small window of recent ids" (in the misconception box: how small, and why a window?)
   - "stop_buffer_length", "chat_completion/serving.py" (code names)
   - "invisible joiner", "style mark" (glossed enough)
   - Figure: the columns "what each gives alone" and "Sent" are explained; "a dash is nothing sent yet" is clear.
3. **EXPLAIN BACK:** The 7B's tokens are pieces of UTF-8 bytes, so a token can end mid-character. The incremental decoder sends nothing until a character's bytes are complete. For the polar-bear emoji, the first two tokens send nothing and the third sends a plain bear. The joiner, snowflake and style mark follow over later tokens, and the screen redraws the bear as a polar bear. With a stop string, the front end also holds back (longest stop string length − 1) characters in case they begin it. vLLM still sends one event per token, with empty text while text is held, so its benchmark's inter-token gaps are not stretched.
4. **QUESTIONS:**
   - "the screen redraws the bear as a polar bear once they have arrived": Does the client have to do anything for that, or does any text renderer handle it? Could a client that renders each chunk separately show a broken emoji?
   - "a client that timed only events carrying text would see one longer gap": Does this make ITL numbers from different benchmark tools incomparable?
   - "Decoding the whole answer every time gives the right text but costs more as the answer grows": How much more? Is it ever used?
5. **MISCONCEPTION:** That a token always maps to whole characters, or a whole word.
6. **FOLLOW:** 5

---

## 9. Batch invariance: why does "always the most likely token" give different answers?

1. **LOST AT:** Main line, the paragraph "How many tokens actually change": "Those are one and two bf16 steps at these scores: a gap between two log-probabilities equals the gap between the two logits (section 1), and on the desk the logits come out of the model's last matrix product in bf16, between 16 and 64 here, and are only then copied to 32-bit floats for the sampler." This sentence chains four facts (bf16 spacing, log-prob gap = logit gap, logits made in bf16, then cast to fp32). I have to reread it twice to see the conclusion: a measured gap of 0.125 means the two logits are one rounding step apart. Earlier, in "Two facts first", "a long prompt is fed in pieces in the same steps as other users' answer tokens" states, as a known fact, something my lesson 1 summary never mentioned (only "lesson 1, section 6, shows one such mixed step").
2. **UNEXPLAINED:**
   - "a long prompt is fed in pieces in the same steps as other users' answer tokens" (not in the lesson 1 summary I have)
   - "the default mode's answers are not errors" ("default mode" is used before the batch-invariant mode is introduced)
   - "split-K" (glossed), "tile size" (tile never defined), "another tensor-core instruction"
   - "Thinking Machines Lab", "Horace He" (fine)
   - "VLLM_BATCH_INVARIANT=1" (an environment variable; fine)
   - "OpenAssistant dataset" (glossed)
   - Aside: "normalisation" (from the transformer page; fine)
   - "22 of the 18,944 results came out different (22 at every batch size tried)": why exactly 22 every time?
   - Figure: "Marks: the first token that differs in another run". With several runs per question, is there one mark per run? Are marks coloured by run?
3. **EXPLAIN BACK:** A serving engine changes which requests share a pass at every step. A GPU matrix product splits its sums differently for different batch sizes, and floating-point addition rounds at each step, so another order can change the last bit of a logit. That changes nothing unless the top two tokens are tied or one or two bf16 steps apart, and then it flips the argmax. On the desk, 14 of 16 greedy answers changed among 64 requests, from only 14 of 3,601 tokens chosen differently. Every first difference was at a tie or near-tie. The same batch run twice gives the same bits. vLLM's batch-invariant kernels made all 16 answers identical across five runs, at 3.3 times the time per token at 1 user and 1.9 times at 64.
4. **QUESTIONS:**
   - "their log-probabilities were equal in 25 cases": When two tokens are exactly tied, how does argmax choose? By lower token id? And why would a tie in one run not be a tie in another?
   - "Why the mode costs 3.3 times even at 1 user, where the batch never changes, was not measured": Does the price fall at large batch sizes, or on a datacenter GPU? Is it worth it for an evaluation run?
   - "vLLM's batch-invariant kernels instead always add each sum on one core": The main line explains only matrix products. Do attention and normalisation also vary with the batch? The at-scale aside says they needed batch-invariant attention too, which suggests yes.
5. **MISCONCEPTION:** That the GPU is "random" or that batching makes answers worse. The page counters both ("the GPU is not random", "None of these answers is wrong"), but the first idea is strong and will survive a quick read.
6. **FOLLOW:** 3

---

## Summary for later

1. **LOST AT:** None. One small inconsistency: the summary says "0.5 to 12.7 µs" where section 6 said "0.49".
2. **UNEXPLAINED:**
   - The recurring figure "One request's life on the desk" (explained by its caption)
   - "vllm.one.*" (a key in a data file; noise)
3. **EXPLAIN BACK:** The model gives 152,064 scores. The sampler masks, edits, reshapes, cuts and draws them in a fixed vLLM order. A schema mask forces the format at a cost of microseconds. Stop conditions are checked on tokens in the engine and on text in the front end. Text is sent only for complete characters. Greedy answers depend on the batch unless batch-invariant kernels are used. The three puzzle results are mapped to sections 2, 9 and 6.
4. **QUESTIONS:**
   - "why one step for 64 users takes under twice one user's time": Is this the same fact as lesson 0's "64 users in 2.5 times the time of one"? The aside in section 5 says they differ, but a reader of the summary alone will not know that.
   - "A real service has hundreds of users at once": If batches change the bits, does every production service give non-reproducible greedy answers? Is that accepted as normal?
5. **MISCONCEPTION:** That the sampler order in the formula line is universal rather than vLLM 0.35.0's.
6. **FOLLOW:** 5

---

## The three places most likely to make a newcomer give up

1. **Section 9, the paragraphs "How many tokens actually change" and "Why the batch changes the bits."** The argument chains bf16 spacing, the log-prob gap equalling the logit gap, the logits being cast after the bf16 matmul, split-K, tiles and tensor-core instructions, and run-to-run membership. Each piece is true, but no single concrete token shows the chain working.
2. **Section 5, from "Where the 7B's own settings come from" to the order paragraph.** Three things land at once: the --generation-config flag (which settings did the earlier runs actually use?), the cost table with unrounded medians and its aside on tokens per second, and the non-commuting bias and penalty argument. The section's clear first half (the " Polar" vs " Their" table) gets buried.
3. **Section 6, the counts and cost paragraphs.** Here come "4 ways to start name" with no reason given, a run of timing numbers (0.49 to 12.7 µs, 0.92, 51 µs, 9.715 vs 9.719, 11.89 vs 11.81, a different workload from section 5, 6.7 ms compile, "no later than the second request's"). Many caveats come before the takeaway, which is "the mask costs nothing you can measure".

(Close behind: the setup paragraph before section 1, with file names, "this page's earlier version" and tab names, which is a wall before any teaching.)

## The single change that would help most

In section 9, show one flipped token concretely before the general explanation. For example: question k at position j, alone the two top logits are A = 20.125 and B = 20.125 (tied, argmax A); among 64 the same two come out 20.125 and 20.25, one bf16 step apart, so B wins; then the answer continues differently. Then add one sentence: "these logits are sums of 3,584 products; added in another order, the last bit moves by one step of 0.125". With that picture first, the bf16-spacing and split-K paragraphs read as the explanation of something already seen, instead of a chain the reader must hold in their head. Also fix the prompt wording in section 7 ("in Arctic winters?" vs the opening's "in the Arctic winter?"), or say if it is a different prompt.
