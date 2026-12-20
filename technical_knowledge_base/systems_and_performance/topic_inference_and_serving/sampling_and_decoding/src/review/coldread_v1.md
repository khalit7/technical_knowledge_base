# Cold read, lesson 2 (text_v1): from logits to text

Reader: an ML engineer who knows PyTorch training, the transformer from zero, and exactly the summaries hw0, inf0, inf1; nothing else about inference.

## Where we are (opening, puzzle table, core ideas, the flow figure)

1. LOST AT: None in the main line. Minor stumble: "Setup: the desk (vLLM 0.35.0 with FlashAttention 2, its attention program on this card; ... prefix caching (reuse of work already done on a repeated prompt start) off for the 16 questions)." Why prefix caching matters to whether answers change is not said (it reappears in section 9, still without a reason).
2. UNEXPLAINED: "the model maker's recommended settings" (which ones is deferred to sections 3 to 5, acceptable); "16 questions" (from where: "the world's chat workload" only appears in section 9, and "the world" is never defined on this page); "sent among 48 others" (the reader must map this onto inf0's batching); "src/runs/l2_desk.json and l2_det.json" (file names in the main line, noise for a reader); "Advanced and Sampler lab tabs"; "lesson 1, ... (being built)" (odd, since the reader has read it); the flow figure's numbered boxes (no step list given in the text, so its elements cannot be checked).
3. EXPLAIN BACK: Lessons 0 and 1 showed the desk turning a prompt into prefill and then one decode pass per answer token, but skipped how each pass's output becomes one token. Three observations set the puzzle: random draws give different answers unless a seed is fixed; always taking the most likely token gives the same answers when questions are sent alone but different answers when they are sent with 48 others; and asking for JSON gives a Markdown code fence unless a JSON schema is supplied. The lesson will explain nine ideas, from logits to batch invariance, in the order vLLM runs them.
4. QUESTIONS:
   - "14 of the 16 changed when the same questions were sent among 48 others": is the model's quality worse in a batch, or just different?
   - "prefix caching ... off for the 16 questions": would prefix caching itself also change answers?
   - "given a JSON schema ... wrote clean JSON": is the schema shown to the model in the prompt, or does it act some other way?
5. MISCONCEPTION: that "always the most likely token" changing in a batch means the GPU is random.
6. FOLLOW: 4

## 1. Logits and softmax

1. LOST AT: Main line, "The vocabulary has 151,665 tokens; the other 399 rows are padding that no text maps to." Why a model has rows that are not tokens is not said, and "padding" already meant something else in lesson 0 (wasted slots in a static batch).
2. UNEXPLAINED: "vocabulary table" (in the definition: is this the output layer, the embedding, or the token list?); "padding" (reason for the 399 rows; collides with lesson 0's term); "top scores of 18.1 to 42.3" (fine, but "top" of what range is only implied); "model.model(ids).last_hidden_state", "lm_head" (fine for an HF user); "z.float()" (why softmax in float32 is not said); "Section 9 explains why two programs give slightly different scores" (forward reference; the 32.4% against 30.4% must be taken on trust until then); "llama31_70b_input_embedding_params_calc", "numbers.json", "published.json" (source noise); figure: "The last row is every other row of the vocabulary together" (clear).
3. EXPLAIN BACK: The model does not output a token: at the end of a pass, the output layer (152,064 × 3,584 for the 7B) multiplies the last position's hidden vector and gives one score, a logit, per vocabulary row. Softmax turns the logits into probabilities, and only differences between logits matter: a gap of 1.0 means e^1 = 2.72 times as likely, and adding a constant to all logits changes nothing. At token 146 of the polar-bear answer, "Compact" (logit 19.25) gets 30.4% and the desk took it; APIs return log-probabilities (−1.19 here). Most steps are much more certain than this one.
4. QUESTIONS:
   - "the other 399 rows are padding that no text maps to": why would a model be built with rows that are not tokens?
   - "Most steps are far more certain than this one: along the 359-token answer the top token had over 99% at 95 positions, and under 50% at 62.": 95 of 359 is about a quarter, so in what sense is it "most"? What is the distribution in between?
   - "the two programs agree on the most likely token at 354 of the 359 positions": if the same weights disagree at 5 positions, which answer is "the model's"?
5. MISCONCEPTION: that the 399 "padding rows" are related to lesson 0's padded batch slots; or that a logit is itself a probability-like number that could be compared across steps (the top scores range from 18 to 42 with no meaning in the absolute value).
6. FOLLOW: 4

## 2. Greedy decoding and sampling

1. LOST AT: Main line, "vLLM draws in a way that gives the same result in one GPU pass for the whole vocabulary (the Gumbel-max trick, Advanced A8), seeded per request and per position." "The same result" as what (the ruler method, or the same distribution)? The reader has just learned one mechanism and is told vLLM uses another without a sentence on what it is. Second stumble, also main line: "they left greedy's text at tokens 26, 24 and 39 (..., the last like greedy's)": if the third answer left greedy's text, how is its heading "like greedy's"? The reader never sees greedy's own first heading.
2. UNEXPLAINED: "Gumbel-max trick"; "seeded per request and per position" (what that implies for reproducibility is only given in section 9's aside); "left greedy's text at token N" (meaning inferred); "top-k and top-p (two cuts of the unlikely tokens)" (forward); "best-of-n, majority vote: Test-time compute and reasoning" (not defined, pointed elsewhere); "beam search" (defined in a clause, detail in Advanced); "repeat itself" (claimed, measured only in Advanced); figure: "a small generator in JavaScript, not vLLM's" (fine).
3. EXPLAIN BACK: Greedy decoding takes the argmax at every step (temperature 0 means greedy in vLLM and OpenAI-style APIs); sampling draws a token at random with its probability, by laying the probabilities out on 0 to 1 and drawing a uniform number; a seed fixes those draws. On the desk, three unseeded requests gave three different answers and three seeded ones gave one answer. Decoders are either search (greedy, beam search) or sampling from a reshaped distribution; a format mask acts before either. Greedy suits extraction and measurement, sampling suits open-ended text; greedy gives the most likely token per step, not the most likely text.
4. QUESTIONS:
   - "vLLM draws in a way that gives the same result in one GPU pass ... (the Gumbel-max trick)": why not the simple ruler method on the GPU, and does the seed then produce the same tokens as on another engine?
   - "Sampling for open-ended text, where always taking the top token tends to repeat itself": why does greedy repeat itself on a large chat model, and how often?
   - "Three requests with seed 1234 gave one answer three times": would the same seed give the same answer on another day, another GPU, or with other users on the server? (Answered only in section 9's aside, and only partly.)
5. MISCONCEPTION: that a seed makes an answer reproducible everywhere (it fixes only the draws, as section 9 later says).
6. FOLLOW: 3

## 3. Temperature

1. LOST AT: None.
2. UNEXPLAINED: "_temperature_kernel in v1/worker/gpu/sample/gumbel.py" (source path in the main line); "skips requests at T 0 or 1" (the reason for 1 is obvious, for 0 it follows); "pass@1", "pass@100" (glossed in the aside, fine); "DeepSeek-R1" (aside); figure: "the rest of the top 20" band and the T selector (clear from the setup).
3. EXPLAIN BACK: Temperature divides every logit by T before softmax; T below 1 widens the gaps so the top tokens take more probability, above 1 narrows them so the tail takes more, and T 0 is defined as greedy. At token 146, "Compact" goes from 71.0% at T 0.5 to 2.6% at T 2, while the 152,044 tail tokens go from 0.14% to 83.5%, because each is tiny but there are very many. So a high temperature mostly adds noise, which is why it is paired with truncation.
4. QUESTIONS:
   - "T = 0 is defined as greedy decoding (no division; the argmax)": is anything between, like T 0.01, numerically safe, or does division blow up in bf16?
   - "OpenAI's Codex paper ... the best temperature was 0.2, and for the best of 100 attempts ... 0.8": how should I choose T for a chat product with one answer per user?
   - "at T 2 a draw lands outside the top 20 five times in six": once one nonsense token is drawn, does the model recover, or does the answer collapse?
5. MISCONCEPTION: that temperature only reorders or sharpens the top few tokens, rather than moving mass into the tens of thousands of tail tokens.
6. FOLLOW: 5

## 4. Truncation: top-k, top-p and min-p

1. LOST AT: Main line, "llama.cpp, by default, applies temperature last, so its cuts see T 1 (Advanced A2 counts the difference)." llama.cpp is not introduced (the reader does not know the engines). Smaller ambiguity in the same paragraph: "top-p on the probabilities of what top-k kept": are those probabilities renormalised over the 20 first, or the original ones?
2. UNEXPLAINED: "llama.cpp"; "renormalise" (defined, fine); "apply_sampling_params in v1/worker/gpu/sample/sampler.py" (source noise); "−∞" (fine); "the dispute over min-p's evaluation" (Sources, Advanced); aside: "the expensive cut" (why sorting 152,064 numbers is expensive on a GPU is not said); figure: "log scale" on the kept-token axis (clear).
3. EXPLAIN BACK: Truncation keeps only some tokens before the draw, sets the others to probability 0 and renormalises. Top-k keeps a fixed count, top-p the smallest top set summing to at least p, min-p every token with at least min_p times the top token's probability. At a confident step top-k still lets in 19 extra tokens, top-p keeps 1; at high temperature top-p needs tens of thousands of tokens to reach 95% while min-p stays small. vLLM applies temperature first, then min-p, then top-k followed by top-p, then draws; the 7B's own settings keep 4 tokens at token 146 and 1 at token 75.
4. QUESTIONS:
   - "The order matters, and vLLM's is fixed.": which order is better, vLLM's or llama.cpp's, and should the same settings be expected to behave the same on both engines?
   - "The 7B's own settings combine two rules (top-k 20, then top-p 0.8 over what is left, at T 0.7)": if min-p adapts better, why do model makers ship top-k plus top-p?
   - "Top-p ... is the expensive cut over 152,064 rows": expensive compared with what, and does it show in the step time? (Section 5's cost table answers it only indirectly.)
5. MISCONCEPTION: that min-p 0.1 keeps tokens with at least 10% probability (it is 10% of the top token's), or that top-p 0.8 keeps a small fixed handful.
6. FOLLOW: 4

## 5. Logit processors and repetition penalties

1. LOST AT: Main line, "The whole pipeline in vLLM 0.35.0. For each request, in this order (...): the mask that forces a format (section 6), logit bias (...), penalties, banned words, any custom processor, for reasoning models a forced end of thinking, then temperature, ...". "Banned words", "custom processor", "reasoning models" and "end of thinking" are new and unexplained, and the quoted reason "bias adds, penalties scale, so the two do not commute" does not fit the frequency and presence penalties, which the section just said subtract. Why putting bias first is the desired order is not said either.
2. UNEXPLAINED: "banned words"; "any custom processor"; "reasoning models", "a forced end of thinking"; "min_tokens" (defined in a clause, fine); "--generation-config vllm" (explained); "64 users" in the cost table (closed loop is known from lesson 0, but the setup is only in Sources); the throughput column: 64 ÷ 18.12 ms = 3,532 tokens/s, yet the table says 3,191, which contradicts lesson 0's "throughput = batch ÷ step time" with no explanation; "18.12" against lesson 0's "64 users in 2.5 times the time of one" (here 1.9 times); "v1/worker/gpu/sample/sampler.py and v1/worker/gpu/model_runner.py" (source noise); "the sampler" (here it includes the penalties; the summary's terms table says a logit processor acts "before the sampler": the word is used two ways).
3. EXPLAIN BACK: Logit processors edit the logits before temperature and truncation: logit bias adds a fixed number to chosen tokens, the repetition penalty divides positive logits (multiplies negative ones) of every token already in the prompt or answer, the frequency penalty subtracts per earlier use and the presence penalty once. At token 150, the 7B's default repetition penalty of 1.05 takes 1.28 off " Polar"'s logit and flips the word to " Their", which shows the penalty also hits correct repeats. The model's generation_config.json sets its defaults, but the desk is started so that only explicit settings apply. The whole sampler costs under 1% of a decode step.
4. QUESTIONS:
   - "Bias comes before penalties on purpose; the code notes that 'bias adds, penalties scale, so the two do not commute'": why is it right that a bias gets divided by the repetition penalty, and how does this apply to frequency and presence penalties, which subtract?
   - "64 users: tokens/s 3,191" with 18.12 ms per token: why is throughput below 64 ÷ step time? Is part of each step spent on other users' prefills?
   - "Modern chat models loop rarely at sensible temperatures; a penalty is a blunt tool, best left at 1 unless you see loops.": then why does the model maker ship 1.05 as the default?
5. MISCONCEPTION: that a 1.05 penalty is a gentle 5% nudge (it subtracts more the larger the logit, and here changes the word); or that the repetition penalty, like frequency and presence, counts only the answer.
6. FOLLOW: 3

## 6. Constrained decoding

1. LOST AT: Main line, "At 64 users, filling the masks one after another at this lesson's median of 0.92 µs per step would take about 0.06 ms per step; how vLLM schedules that work alongside the GPU's pass was not measured here." The 0.92 µs median was never given (only the 0.49 to 12.7 µs range and 51 µs for 19 steps, a mean of 2.7 µs), and the reader cannot tell whether mask filling blocks the GPU. Earlier in the same paragraph the nested parentheses ("(11.89 against 11.81 ms; this run used the world's chat prompts with short JSON answers (107 to 130 tokens on average), not section 5's ...)") make the comparison hard to hold.
2. UNEXPLAINED: "keep the text so far valid" (the text so far is never valid JSON until the end; "can still be completed to valid JSON" is meant); "xgrammar", "llguidance", "outlines" (named only as libraries, acceptable); "\"structured_outputs\": {\"json\": schema}" (fine); "control character"; "0.92 µs" median; "the 3.6% spread between the repeats"; "the world's chat prompts"; why compiling (6.7 ms) did not delay the first request; asides: "pushdown automaton", "stack", "context-free grammar" (CS terms an ML engineer may not have); figure: the two tabs "Allowed per step" and "First step: without and with the mask" (described in setup, fine).
3. EXPLAIN BACK: Constrained decoding compiles a JSON schema into a grammar and, before each token, sets the logit of every token that would break it to −∞, using a bitmask over the vocabulary. On the extraction prompt the model put 99.71% on a code fence; with the schema only 7 opening-brace tokens were allowed at the first step, the renormalised choice was "{\n", and from there the model wrote the same object it wanted anyway, without the fence. The number of allowed tokens ranges from 1 to 147,124 per step; filling the mask took microseconds on the CPU, and the time per token did not change measurably. The mask guarantees the form, not the facts: a required field the text cannot fill will be invented.
4. QUESTIONS:
   - "A new schema's first request did not start later than its second ... Compiling this schema into a grammar took 6.7 ms once.": where did the 6.7 ms go? Is it hidden, cached, or done before timing starts?
   - "how vLLM schedules that work alongside the GPU's pass was not measured here": at hundreds of users with long strings, does mask filling on the CPU become the bottleneck of a step?
   - "Sent with the schema ... the grammar allows 7 tokens at the first step": does the model ever see the schema, or only the mask? If only the mask, why did it write the right field names?
5. MISCONCEPTION: that the schema is given to the model as part of the prompt and the model "follows" it (it is only a mask; the field names came from the prompt's own wording).
6. FOLLOW: 4

## 7. Stop conditions

1. LOST AT: Main line, "after every step the engine's scheduler looks at each request's newest token (check_stop in v1/core/sched/utils.py) and frees a finished request's place in the batch and its KV cache at once." "Scheduler" is not defined anywhere the reader has been, and how the engine and the front end are separate processes is new.
2. UNEXPLAINED: "stop_reason" (a table column, never defined); "scheduler"; "the front end, the process that turns tokens into text" (lesson 0's front end handled HTTP and the template; that it is a separate process from the engine is new); "tells the engine to drop the request" (with what delay?); "include_stop_str_in_output" (explained by the table, fine); "18241" (explained); figure: blue and orange bars (explained).
3. EXPLAIN BACK: An answer ends on the end token, a stop token id, a stop string or max_tokens, and finish_reason says "stop" or "length". On the desk, each condition cut the same 359-token answer exactly where it was met. Token conditions are checked by the engine after every step, which frees the request's slot and cache at once; stop strings are searched in the text by the front end, which cuts the text and tells the engine to drop the request. A stop string can match inside a token (" Arctic" contains "Arctic"), and a stop id counts as an answer token but its text is not sent.
4. QUESTIONS:
   - "on a match, cuts the text and tells the engine to drop the request": since the front end is a separate process, can the engine already have computed one or more extra tokens by then, and are they paid for?
   - "none of the five ran a token further": is that true in general for stop strings, or only because this was one request on a quiet server?
   - "min_tokens works the other way round": what happens if a stop string appears before min_tokens is reached?
5. MISCONCEPTION: that max_tokens counts the prompt too, or that a stop string saves as much work as a stop token id.
6. FOLLOW: 4

## 8. Incremental detokenization

1. LOST AT: None in the main line. Small gap: "The incremental decoder keeps a small window of recent ids and sends only the new complete part." Why a window of ids is needed rather than a buffer of leftover bytes is not said.
2. UNEXPLAINED: "DecodeStream", "FastIncrementalDetokenizer" (library names, acceptable); "a style mark" and "an invisible joiner" (fine); "bytes 20 f0 9f" (hex, fine for an engineer); "(the longest stop string's length − 1)" (why minus 1 not stated, though inferable); aside: "merges frequent byte sequences" (pointed to Tokenizers, fine); figure: the "Sent" column and dash (explained).
3. EXPLAIN BACK: The 7B's tokens are byte pieces, and UTF-8 characters are 1 to 4 bytes, so a token can end inside a character. Decoded alone such a token gives "�"; the incremental decoder sends nothing until the bytes complete a character, as with the bear emoji, whose first part is sent only after the third token. Text made of whole-character tokens streams at once. With a stop string, the front end also holds back the last (length − 1) characters until it knows they do not start the stop string.
4. QUESTIONS:
   - "The user sees the text a few characters late": does this hold-back show up in measured TTFT or ITL from lesson 1, and should a benchmark measure tokens or text?
   - "keeps a small window of recent ids": how small, and why is a window needed if only bytes are split?
   - "the polar-bear emoji is four characters": the decoder sends " 🐻" after the third token; will a client briefly show a plain bear and then a polar bear?
5. MISCONCEPTION: that each token is a whole character or word, so streaming token by token is always safe.
6. FOLLOW: 4

## 9. Batch invariance

1. LOST AT: Main line, "Even the two runs among 64 disagree with each other on 11 of the 16 answers, because which requests share each step depends on when each one started and finished." With only lesson 0's static batching, a reader pictures a batch fixed from start to finish; that the set of requests in a pass changes every step is lesson 3's material and is not said here. Second stop, main line: "neighbouring bf16 numbers are 0.125 apart between 16 and 32 and 0.25 apart between 32 and 64": the reader knows bf16 only as "16 bits, 2 bytes"; why its spacing is that (8 significant bits) is not given.
2. UNEXPLAINED: why the batch composition changes step to step; bf16 spacing; "the GPU programs that compute them split those sums into pieces chosen for the shape of the whole batch" (why they do so, for speed, is not said); why prefix caching had to be off; "the world's chat workload"; "3,661 tokens" (why batch-invariant answers are longer than default ones); why batch-invariant kernels cost 3.3 times at 1 user, where the batch does not change; aside: "noise from a hash of the seed, the position and the token", "noisy scores" (depends on the Gumbel-max trick, which only Advanced explains); "Qwen3-235B-A22B" (naming not explained); figure: "Before / After" tabs and marks (clear).
3. EXPLAIN BACK: A GPU gives the same bits for the same batch, but floating-point addition is not associative, and the GPU programs split each long sum according to the shape of the whole batch, so a request's logits differ in the last bit when other requests share its pass. That only matters at a near-tie: every first difference on the desk was at a tie or one or two bf16 steps from one, and only 14 of 3,601 tokens were chosen differently, though the rest of each answer then diverges. Batch-invariant kernels (VLLM_BATCH_INVARIANT=1) add in the same order whatever the batch, which made all 16 answers identical across five runs, at 3.3 times the time per token for one user. Seeds fix the draws; batch invariance fixes the scores; reproducibility needs both.
4. QUESTIONS:
   - "31.9 ms per output token at 1 user instead of 9.72 (3.3 times)": why is it so much slower even with one user, and is the price smaller on a datacenter GPU?
   - "which requests share each step depends on when each one started and finished": so the batch changes every step? How does a server decide that? (Lesson 3, but not flagged here.)
   - "with prefix caching off so that no run reused another's work": would reusing cached work also change the bits, and is that another source of nondeterminism to fix?
5. MISCONCEPTION: that the batch-invariant answer is the "correct" one and the default answers are errors (the page says "reproducible is not the same as identical to another program", but a newcomer may still read the 14 of 16 as a quality loss).
6. FOLLOW: 3

## Summary for later (core ideas, formulas, puzzle answered, terms, the recurring picture)

1. LOST AT: None.
2. UNEXPLAINED: "vLLM hashes seed, position and token" (puzzle table; the main line of section 2 said only "seeded per request and per position"; the hash is in section 9's aside); "0.5 to 12.7 µs" (section 6 said 0.49); terms table "An edit of the logits before the sampler" (section 5 counted processors inside the sampler's cost).
3. EXPLAIN BACK: The model outputs one score per vocabulary row; the sampler turns them into a token through a fixed order of edits (grammar mask, bias, penalties), temperature and cuts, then the draw; the engine checks stop tokens, the front end detokenizes, checks stop strings and streams. The three puzzles are answered: seeds fix draws, the batch changes the arithmetic at near-ties, and a grammar mask forbids the fence. Next lesson covers how the server forms batches.
4. QUESTIONS:
   - "Every measurement so far had one user, or a few sent together without asking how the server combines them": does any of the sampler's cost (under 1%) or the mask filling grow with hundreds of users?
   - "VLLM_BATCH_INVARIANT=1 fixed all 16 at 3.3 times the time per token": in practice, do services run with it on?
5. MISCONCEPTION: that the sampler is part of the model (the lesson argues against it, but the order diagram mixes model and front-end steps in one line).
6. FOLLOW: 4

## The three places most likely to make a newcomer give up

1. Section 5, "The whole pipeline in vLLM 0.35.0" paragraph: a ten-stage list with four unexplained stages (banned words, custom processor, reasoning models, forced end of thinking), followed by a quoted "do not commute" reason that does not fit two of the three penalties. It comes right after a cost table whose throughput column (3,191 tokens/s) contradicts lesson 0's throughput = batch ÷ step time (64 ÷ 18.12 ms = 3,532) without comment.
2. Section 6, "What it costs, measured": six measurements in one paragraph, nested parentheses about which prompts were used, an unstated 0.92 µs median, a compile time that did not delay the first request without a reason, and an open "not measured" about CPU work overlapping the GPU.
3. Section 9, "How many tokens actually change" and the claim about the two runs among 64: the argument rests on bf16 spacing that was never explained and on batches that change every step, which the reader has not been taught (lesson 0 only showed a fixed static batch). This is the main puzzle of the lesson, so losing the thread here costs the most.

## The single change that would help most

In section 9, add two short sentences where the reader stops: that a serving engine changes the set of requests in its pass at every step, as requests arrive and finish (named here, taught in lesson 3), so a request's batch is never the same twice; and that bf16 keeps 8 significant bits, so numbers between 16 and 32 are 0.125 apart. To make room, move the vLLM file and function names (gumbel.py, sampler.py, check_stop, detokenizer.py and the rest) from the main paragraphs of sections 3 to 9 into each section's Sources line, where they already partly sit.
