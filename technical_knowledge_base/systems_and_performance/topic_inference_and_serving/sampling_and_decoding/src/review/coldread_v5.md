# Cold read, lesson 2 (text_v5): Sampling, the sampler and what leaves the server

Reader: ML engineer, knows the transformer page and the summaries hw0, inf0 and inf1 only.

## Where we are (opening, puzzle, setup, core ideas, figure)

1. LOST AT: None in the main line. The recap is self-contained and the puzzle table is concrete. Figure "The end of one decode step": the text says "Each box ... carries its section's number. The boxes stand in the order vLLM 0.35.0 runs them", but nothing in the text lists the boxes, so a reader cannot check that order until section 5 (and the summary's chain) gives it.
2. UNEXPLAINED: "the model maker's recommended settings for drawing tokens at random" (which settings, and the setup aside says the runs left out the penalty on repeats, so they were not quite the recommended ones); "FlashAttention 2" (glossed in the aside only as "its attention program"); "Advanced and Sampler lab tabs" (pointers only); "src/runs/l2_desk.json" (fine as a source).
3. EXPLAIN BACK: A pass ends with "the next token", but lessons 0 and 1 skipped how that token is chosen. Three things the desk did make the puzzle: random draws gave three different polar-bear answers, while a fixed seed gave one answer three times; always taking the most likely token gave the same 16 answers twice when each was sent alone, but 14 of the 16 changed when they were sent among 48 others; and the JSON request came back wrapped in a Markdown fence until a JSON schema was given. The lesson will explain how a vector of scores becomes a token, why these happen, and how to force a format, through 9 named ideas.
4. QUESTIONS:
   - "14 of the 16 changed when the same questions were sent among 48 others": if no randomness is involved, where can a difference come from at all? (Answered in section 9; the hook works.)
   - "the same weights, given a JSON schema ..., wrote clean JSON": is the schema put into the prompt, or does the server enforce it some other way? (Section 6 answers.)
   - "with the model maker's recommended settings": who decides those settings, and does a server apply them automatically? (Section 5 answers.)
5. MISCONCEPTION: That the 14 changed answers are a bug or GPU randomness. The opening says "not wrong", but the reader carries "nondeterministic GPU" until section 9.
6. FOLLOW: 4 (main line fine; the figure's box order is asserted, not shown in text).

## 1 Logits and softmax

1. LOST AT: None in the main line. One snag: "the scores the model's last layer ... gives every row at the end of a forward pass, one number per row". Here "row" means a row of the output table (one per vocabulary entry), but in inf0 a "row" was a token position in a step ("engine step: rows (token positions)"; "slots (a request's row in every step)"). A reader may briefly read "every row" as every position of the batch. Main line.
2. UNEXPLAINED: "tiles, the blocks of a matrix that one GPU core computes at a time" (glossed, but this is a side trip in the main line; "GPU core" against hw0's "SM" is not tied together); "hidden vector (3,584 numbers, the model's summary of the text so far)" (fine for this reader); "max_logprobs" (aside, glossed); "lm_head" (code note, glossed).
3. EXPLAIN BACK: The model never outputs a token. Each step ends with one logit per vocabulary row (152,064 for the 7B: 151,665 tokens plus 399 spare rows that never come close to being chosen), made by multiplying the last position's hidden vector by the output layer. Softmax turns the logits into probabilities, and only differences between logits matter: a gap of 1.0 means e times as likely, and adding a constant to all of them changes nothing. At token 146, "Compact" (19.25) gets 30.4% and "Small" 11.2%, and the 152,044 rows outside the top 20 share 11.6%. Log-probabilities are what APIs return as logprobs; most steps are far more certain than token 146.
4. QUESTIONS:
   - "which moved the top 20 log-probabilities by up to 0.75 along this answer" (aside): 0.75 is a factor of about 2 in probability. Can a different summation order and rounding really move a score that much, and is either program's number "the true" probability? (Section 9 says one bf16 step is 0.125; 0.75 is six steps, and this is not reconciled.)
   - "Softmax turns them into a probability distribution": why exp and not plain normalisation? Is this the same softmax whose cross-entropy the model was trained with, so that T 1 is "the trained distribution"?
   - "the 152,044 rows outside the top 20 share 11.6%": is that tail mostly junk or plausible words? (Section 3 says "almost always ... makes no sense", but only at T 2.)
5. MISCONCEPTION: That the logprobs an API returns are the model's exact probabilities. The aside shows two programs giving 32.4% and 30.4% for the same weights, but a reader who skips it will treat API logprobs as ground truth.
6. FOLLOW: 4 (the tiles and spare-rows detail slows the main line but does not lose the reader).

## 2 Greedy decoding and sampling

1. LOST AT: Main line: none, though "vLLM uses one of two methods that pick each token with exactly its probability ... without walking the tokens one by one" asks the reader to wait for an aside. Aside: "and the server is not set to return processed log-probabilities (a server setting, logprobs_mode)". What "processed" log-probabilities are, and why they would rule out the fused sampler, is not said.
2. UNEXPLAINED: "temperature, top-k and top-p ... (0.7, 20 and 0.8: sections 3 and 4)" (forward references used in a measured run before they are taught; acceptable but heavy); "Gumbel noise ... the maths ... in Advanced A8" (aside, on trust); "FlashInfer's fused sampler" (glossed); "best-of-n, majority vote: Test-time compute and reasoning" (named, not explained); "Holtzman et al. ... Figure 4" (a citation, not an explanation).
3. EXPLAIN BACK: Greedy decoding takes the argmax at every step (temperature 0 in vLLM and OpenAI-compatible APIs); sampling draws a token with its probability, by laying the tokens out on a 0-to-1 ruler and drawing a uniform number. A seed fixes the sequence of random numbers, so the same seed gives the same draws; without a seed the desk wrote three different answers, and with seed 1234 one answer three times. Everything between the logits and the chosen token is the sampler (mask, edits, temperature, cuts, draw). Search (greedy, beam) is deterministic; sampling draws at random. Greedy suits extraction and measurement; sampling suits open-ended text, where greedy tends to repeat.
4. QUESTIONS:
   - "vLLM uses the fused sampler only when some request in the batch ... asks for top-k or top-p, none is greedy, none has a seed" (aside): why have two methods at all? Presumably the fused one is faster, but the page never says why it is preferred, or by how much.
   - "always taking the top token tends to repeat itself": every measurement in the course is greedy. Do the 7B's greedy answers loop? (Section 5 later says "Modern chat models loop rarely at sensible temperatures", which seems to pull the other way.)
   - "Three requests with seed 1234 gave one answer three times (sent alone each time ...)": would the same seed give the same answer on another day, after a restart, on another card? (Section 9 gives a partial answer.)
5. MISCONCEPTION: That the measured sampled runs could land in the 11.6% tail. The ruler and the 69.6% check are at T 1 with nothing cut, but the measured runs used T 0.7, top-k 20 and top-p 0.8, which keep only 4 tokens at token 146. A reader can mix the two.
6. FOLLOW: 4.

## 3 Temperature

1. LOST AT: None.
2. UNEXPLAINED: "_temperature_kernel in v1/worker/gpu/sample/gumbel.py" (a source pointer, harmless); "pass@1 ... pass@100" (aside, glossed); "DeepSeek-R1's card" (aside).
3. EXPLAIN BACK: Temperature divides every logit by T before softmax: below 1 the gaps grow and the top tokens gain, above 1 they shrink and the tail gains, and T 0 is defined as greedy. At token 146 "Compact" goes from 71.0% at T 0.5 to 2.6% at T 2, while the tail outside the top 20 goes from 0.14% to 83.5%, because there are 152,044 tail tokens. A higher temperature makes every unlikely token likelier, mostly noise, so it is paired with the cuts of section 4. vLLM divides each request's logits by its own T and skips T 0 and 1.
4. QUESTIONS:
   - "0.7 (the 7B's own setting)": why would a model's makers recommend sampling below its own T 1 distribution? Is the trained distribution too flat to use as it is?
   - "for one attempt ... the best temperature was 0.2, and for the best of 100 attempts ... 0.8" (aside): is there a rule for choosing T for chat, or is it trial and error?
   - Does temperature ever change the greedy choice? (Implied no, but not said.)
5. MISCONCEPTION: That T 0.7 "removes" the tail. It shrinks it (1.7% outside the top 20 at token 146) but leaves every token possible; only the cuts remove tokens.
6. FOLLOW: 5.

## 4 Truncation: top-k, top-p and min-p

1. LOST AT: None in the main line. One sentence needs rereading: "Min-p 0.1 keeps the tokens with at least a tenth of the top token's probability, not those above 10% of the total, its cut moves with the top token, and it stays small at any temperature" (a comma splice that runs three claims together).
2. UNEXPLAINED: "llama.cpp ... lesson 9" (glossed); "Triton kernel ... pivot search" (aside, glossed); "the dispute over min-p's evaluation" (pointer to Advanced).
3. EXPLAIN BACK: Truncation keeps only some tokens before the draw, gives the rest −∞ and renormalises. Top-k keeps a fixed count, top-p the smallest top set reaching p, and min-p every token with at least min_p times the top token's probability. Counted over all rows, top-k lets 19 tokens with 5% in at a confident step, top-p keeps tens of thousands at high T, and min-p stays small at any T (26 at T 2). vLLM applies temperature first, then min-p, then top-k, then top-p over what top-k kept; llama.cpp applies temperature last by default. The 7B's own settings keep 4 tokens at token 146 and 1 at token 75.
4. QUESTIONS:
   - "a request's logits go through temperature, then min-p, then top-k and top-p together": why does vLLM put min-p before top-k, and temperature before every cut, when llama.cpp does the opposite? Which order is better, and do the model makers' recommended settings assume one? (The order is stated, the reason is not; Advanced A2 is said to count the difference.)
   - "With a high temperature, pair top-p with top-k, or use min-p": if min-p behaves this well, why do the 7B's makers ship top-k plus top-p instead?
   - When top-k and top-p are both set and disagree, is the result always the smaller set? (Implied by "top-p on what top-k kept", not stated as such.)
5. MISCONCEPTION: That top-p 0.8 keeps tokens whose probability is above 0.8, or that min-p 0.1 keeps tokens above 10%. The page heads off the second; the first is common and only the definition guards against it.
6. FOLLOW: 4.

## 5 Logit processors and repetition penalties

1. LOST AT: Main line: "That makes it the one edit here that depends on a logit's absolute size: section 1's rule that only differences between logits matter still holds for the softmax, but adding the same number to every logit before this penalty would change how much it takes off each one." This is correct but dense: a reader has to stop and work out that a constant added to every logit changes how much the division takes off. Second stop: "launched after the forward pass, outside the CUDA graph that replays it (lesson 1)". The CUDA graph comes from the hardware lesson (hw0), and the lesson 1 summary does not mention one, so "(lesson 1)" sends the reader to the wrong place.
2. UNEXPLAINED: "CTRL paper" (named only); "--generation-config vllm" (glossed by its effect); "64 users" (the aside explains the closed loop; inf0 defines it); "bad_words", "custom processors", "thinking budget", "min_tokens" (aside only, but they reappear in the summary's formula chain); "logprobs_mode" (not here, but see section 2).
3. EXPLAIN BACK: Logit processors edit the logits before temperature and the cuts. Logit bias adds a fixed amount per token; the repetition penalty divides positive logits (multiplies negative ones) of every token seen in the prompt or answer, once per token; the frequency penalty subtracts per use in the answer; the presence penalty subtracts once. At token 150 the 7B's own 1.05 turns " Polar" (49.3%) into " Their" (67.6%), because dividing a logit near 27 by 1.05 takes off 1.28. The 7B ships these defaults in generation_config.json, but the desk is started so that only explicit settings apply. The whole sampler costs under 1% of a step (0.08 ms at 1 user, 0.15 ms at 64), and vLLM runs mask, bias, penalties, temperature, min-p, top-k and top-p, then the draw, in that fixed order.
4. QUESTIONS:
   - "Logit bias comes before the repetition penalty, so a bias is divided along with the logit": was that a choice? A user who sets bias +5 gets less than +5 on a seen token. Is that intended, and do other engines do the same? (The code comment explains that the two do not commute, not why this order was chosen.)
   - "Modern chat models loop rarely at sensible temperatures": against section 2's "always taking the top token tends to repeat itself". Does the 7B loop at temperature 0, which every course run uses? There is no evidence for "rarely".
   - "the penalty pushes the model off it": did " Their" itself appear earlier in the answer or the prompt? If the reader doesn't know, they can't tell why only " Polar" lost.
   - "Sampling instead of greedy adds 0.08 ms per token at 1 user and 0.15 ms at 64 users": why does it nearly double at 64 users if the sampler runs once over a batch? (Presumably 64 × 152,064 numbers, but not said.)
5. MISCONCEPTION: That a 1.05 penalty is a gentle 5% nudge to a token's probability. The page shows 49.3% falling to 21.3%; a skimmer will still think of r as a percentage on probability rather than a division of the logit.
6. FOLLOW: 3 (rules and example are clear; the order paragraph, the absolute-size remark, the cost table and two asides make the densest main line in the lesson).

## 6 Constrained decoding

1. LOST AT: Main line: "4 ways to start name (the tokens n, na, nam and name)". JSON keys start with a quote mark, so where did the quote go? The reader has to guess that an earlier token carried it (the aside's ", ␣" hints at this only for later keys), and does not know which token was chosen just before. Second stop: "Between fields, 425 tokens, almost all of them whitespace". Why would whitespace be allowed between fields? The reason (vLLM allows any JSON spacing) is only in the aside.
2. UNEXPLAINED: "{\n" (readable for a Python user, but never said to mean brace plus line break); "pushdown automaton", "stack" (aside, half-glossed); "context-free grammar" (at-scale aside, not glossed); "xgrammar", "llguidance", "outlines" (aside, named); "the grammar library's [cache], up to 512 MB" (fine); "tokenizer info ... with the 14 special tokens removed" (sources).
3. EXPLAIN BACK: Constrained decoding compiles a JSON schema into a grammar that tracks where the text so far stands. Before each token it builds a bitmask of tokens whose every character keeps the text completable, and gives every other token −∞. Without a schema the 7B put 99.71% on a Markdown fence. With it, only 7 opening-brace tokens were allowed at step 1; renormalised, "{\n" took 99.57%, and the rest of the answer was what the model wanted anyway, 19 tokens of clean JSON. Filling the mask took microseconds per step on the CPU, the time per token did not change measurably, and compiling the grammar (6.7 ms) did not delay the first request. The mask guarantees the form, not the facts: a required field the text cannot fill gets an invented value.
4. QUESTIONS:
   - "The schema itself was not in the prompt (vLLM does not add it)": then how did the model know the field names? Here the prompt named them in words. What happens if the prompt does not mention the fields: does the grammar force keys the model gives near-zero probability, and does the text degrade?
   - "Why the 6.7 ms compile did not show in the first token was not traced" (aside): if the request waits until the grammar is ready, a 6.7 ms wait should show in a 20 ms TTFT. The page leaves a visible contradiction open.
   - "All of this is one small schema; larger schemas were not measured": does the "free" result hold for a large nested schema or hundreds of users with different schemas? (The aside gives xgrammar's own under-40 µs claim, so partly.)
5. MISCONCEPTION: That constrained decoding is free in general. The measured result is one two-field schema on one card, and a newcomer will generalise "no measurable cost" to every schema and load.
6. FOLLOW: 4.

## 7 Stop conditions

1. LOST AT: None.
2. UNEXPLAINED: "check_stop", "check_stop_strings" (code pointers, harmless); "the scheduler" (glossed here; a reader may wonder whether this is the same as inf0's queue); "frees ... its KV cache at once" (fine).
3. EXPLAIN BACK: An answer ends at the end token, a stop token id, a stop string, or max_tokens, and finish_reason says "stop" for the first three and "length" for the cap, with stop_reason naming which string or id matched. Token conditions are checked by the engine's scheduler after every step, which frees the request at once. Stop strings are searched in the generated text (not the prompt) by the front end, which cuts the text and tells the engine to drop the request; extra steps the engine ran meanwhile are thrown away. A stop string can match inside a token ("Arctic" inside " Arctic"), and a stop id is a different token from look-alikes (" fur" against " Fur").
4. QUESTIONS:
   - "The engine may run a step or more for that request before the message arrives": how much does that waste on a busy server with many stop strings? Is that wasted work why token checks are preferred? (Not measured; the reason for keeping strings in the front end, that the text exists only there, is implied rather than said.)
   - "the end token, counted as the 359th token": does the end token count against max_tokens and against billing or usage? Does a stop id's hidden token count?
   - "min_tokens works the other way round": what happens if max_tokens is smaller than min_tokens?
5. MISCONCEPTION: That finish_reason "stop" means the model chose to end. The page heads this off with stop_reason, but it is the natural reading.
6. FOLLOW: 4 (clear; the engine and front-end split is new but well glossed).

## 8 Incremental detokenization

1. LOST AT: Main line: "The desk still sends one event per token, its text empty while held, because it runs no reasoning or tool parser (with one, an event with nothing to show can be skipped; chat_completion/serving.py)." "Reasoning parser" and "tool parser" are never defined, and nothing says why having one would allow skipping empty events. The sentence after it (the benchmark client counting empty events, 2 steps of TTFT) is a further detour.
2. UNEXPLAINED: "reasoning or tool parser"; "DecodeStream", "FastIncrementalDetokenizer" (named, fine); "an invisible joiner ... a style mark" (glossed but unfamiliar: zero-width joiner and variation selector); "get_next_output_text", "stop_buffer_length" (pointers).
3. EXPLAIN BACK: Byte-level tokens can end in the middle of a UTF-8 character, so decoding a token alone can give "�". The incremental decoder (DecodeStream, used by vLLM) sends nothing until a character's bytes are complete. The polar-bear emoji's first bear appears only after its third token, and the joiner, snowflake and style mark follow over the next four. With a stop string, the front end also holds back (its length − 1) characters until it knows they don't start the string, so the first events can be empty (2 on the polar-bear answer). A token is bytes; the user is sent characters.
4. QUESTIONS:
   - "it keeps back (the longest stop string's length − 1) characters": why length − 1 and not length? (The reason, that a full match would already have fired, is easy but not stated.)
   - "a client that timed only events carrying text would see its first token later, by those 2 steps": so which is the real TTFT, the first event or the first visible text? The latency lesson defined TTFT as t_1 − t_0; which t_1 is that?
   - "the screen redraws the bear as a polar bear once they have arrived": does the client have to do anything, or does the browser's text rendering handle it? Could a client that writes each event to a file break the emoji?
5. MISCONCEPTION: That each streamed event carries exactly one token's text, so counting events with text counts tokens (the page's own TTFT caveat shows this is wrong).
6. FOLLOW: 3 (the UTF-8 part is a 5; the stop-string hold-back paragraph packs the rolling window, empty events, parsers and the benchmark client together).

## 9 Batch invariance

1. LOST AT: Main line: "and long prompts are fed in pieces beside other users' answer tokens (lesson 1, section 6, shows one such step; lesson 3 teaches it)". Nothing in the lesson 1 summary mentions feeding prompts in pieces, so the reader has not seen this; at least it is flagged as coming. Earlier, "GPU programs choose the order of their additions by the size of the batch" is a bare claim in the main line; the reason (split-K, tile choice) is in the closed aside, which counts as given, but the main line's own explanation is one assertion.
2. UNEXPLAINED: "bf16 numbers between 16 and 32 are 0.125 apart" (the reason is in the aside); "split-K" (aside, glossed); "Thinking Machines Lab ... Horace He" (named); "normalisation" in "batch-invariant matrix products, normalisation and attention" (at-scale aside: RMSNorm from the transformer page, but not tied to it); "the OpenAssistant dataset" (glossed); "prefix-cache contents", "long prompts cut into the same pieces" (Tempting-but-wrong box: both new mechanisms, only partly met).
3. EXPLAIN BACK: Batch invariance means a request's logits are bit-for-bit the same whatever else shares its pass, and vLLM's default kernels do not have it. Each logit is a long sum in bf16, and GPU programs pick how to split and order their additions by batch size. Since floating-point addition rounds, another order can move a logit by one bf16 step (0.125 near 20). That matters only at a tie or near-tie, as at token 201, where " can" and " often" were tied alone and " often" led by one step among 64. The same batch gives the same bits, but a different batch flipped 14 of 16 greedy answers, at only 0.4% of tokens, every one a near-tie. VLLM_BATCH_INVARIANT=1 made all 16 answers identical across five runs, at 3.3 times the time per token at 1 user; invariance holds on one machine and one software version.
4. QUESTIONS:
   - "The logits leave the model's last matrix product in bf16" (aside): would computing just the output layer, or just the logits, in fp32 remove most exact ties cheaply? (It would not remove order dependence earlier in the 28 layers, but the reader is left to wonder.)
   - "Why the mode costs 3.3 times even at 1 user, where the batch never changes, was not measured": is this the price of invariance or of immature kernels? The aside gives Thinking Machines' 2.1 times falling to 1.6 with a better attention kernel, which hints the latter. Will it get cheaper?
   - "None of these answers is wrong": for evaluations scored at temperature 0, how much can a benchmark score move from batch effects alone? Is 0.4% of tokens enough to change accuracy?
5. MISCONCEPTION: That the GPU is randomly nondeterministic (race conditions) and that a seed or temperature 0 fixes it. The page says "the GPU is not random", but the folk belief is strong, and the seeded check aside is closed by default.
6. FOLLOW: 4 (strong worked example; the main line leans on the aside for the "why" and on an unseen lesson-1 section for chunked prompts).

## Summary for later, puzzle answered, terms, recurring picture

1. LOST AT: "vLLM 0.35.0's order: logits → grammar mask → bias (with min_tokens) → penalties → banned words, custom processors → thinking budget → temperature ..." A reader who skipped section 5's closed aside meets "banned words", "custom processors", "thinking budget" and "min_tokens" here for the first time, in a formula block meant to be a reference.
2. UNEXPLAINED: the items above; "the course world's canonical request" (known from inf0); "vllm.one.*" (source).
3. EXPLAIN BACK: The model outputs a vector of scores, and the sampler (mask, processors, temperature, cuts, draw) decides the token, in a fixed vLLM order. Formats are forced by a grammar mask at microsecond cost. Answers end on token checks in the engine or string checks in the front end, and text is sent only when characters are complete. The puzzle's three behaviours come down to random draws fixed by a seed, near-ties flipped by batch-dependent arithmetic, and a mask that allowed only braces. Lesson 3 asks why 64 users cost under twice one user's step.
4. QUESTIONS:
   - "18.11 against 9.72 ms per token, section 5": the reader has also seen inf0's "64 users in 2.5 times the time of one" and section 9's 34.7 against 31.9 in the invariant mode. Which of these ratios will lesson 3 explain? (Section 5's aside reconciles 1.9 against 2.5, but the summary restates only one.)
   - "every token is detokenized and streamed as it is made": in light of section 8, not every token: some events are empty. Does the recurring picture's "stream" include the hold-back?
5. MISCONCEPTION: That the summary's order chain is the whole sampler for every request. Most stages are skipped unless asked for (temperature 0 and 1 skipped, logits untouched when nobody asks), which the chain does not show.
6. FOLLOW: 5.

## The three places most likely to make a newcomer give up

1. Section 5's main line after the table: the absolute-size remark, the generation-config paragraph, the cost table with its unrounded-median correction, then the order paragraph with the commute argument and its exception. Six separate points in a row, where the rest of the lesson keeps one idea, one example, one rule.
2. Section 8's stop-string paragraph: the rolling hold-back, then empty events, then the undefined "reasoning or tool parser", then the benchmark client's TTFT counting, all in one paragraph after a clean UTF-8 explanation.
3. Section 9's mechanism in the main line: "GPU programs choose the order of their additions by the size of the batch" with the reason only in a long closed aside, and "long prompts are fed in pieces" pointing to a lesson-1 section the reader's summary does not contain. The section is the puzzle's payoff, and its "why" is one hop away.

Single change that would help most: give the main line of sections 5 to 9 one discipline: idea, worked example, rule, and one measured cost. Move the implementation and measurement caveats (unrounded medians, which vLLM file, the benchmark client's event counting, the parser exception, the "not traced" compile note) into the existing asides. In exchange, promote one sentence of the split-K reason into section 9's main line ("for a small batch the program splits each long sum across several cores to keep them busy, so the pieces are added in another order"), and gloss "prompts fed in pieces" in a clause there.
