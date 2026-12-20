# Cold read, lesson 2 (v6): sampling, constraints, stops, detokenization, batch invariance

Reader: ML engineer, knows the transformer, softmax and cross-entropy from training, has read only the hardware lesson 0 and inference lessons 0 and 1 summaries.

## Where we are (opening, puzzle, table, roadmap)

1. LOST AT: "This lesson's question: three things the desk did on the same polar-bear question." (main line). Only the first puzzle is about the polar-bear question. The second is about "16 answers" from 16 questions that have not been introduced: which 16, and is the polar-bear question one of them? (Section 9 says so.) The third is a different prompt, the JSON extraction. I had to reread to see that the three things are three different experiments. Not a real stop, but a stumble in the first paragraph.
2. UNEXPLAINED: "the same 16 answers" / "16 questions" (which questions: not said until section 9); "sent among 48 others" (sent how? at once? This becomes "batch" only in section 9); in the aside: "FlashAttention 2", "the Advanced and Sampler lab tabs", "GPT-2 small" (I can guess), "src/runs/l2_desk.json" (file names; noise for a learner). The diagram caption's "dashed" box (9) and its "property of the whole step rather than a stage" are clear enough.
3. EXPLAIN BACK: The model's last pass gives a "next token", and this lesson explains how that token is chosen and what the server does on the way out. Sampled three times with the model's own settings, the desk wrote three different answers; with one seed, one answer three times. Greedy answers repeated when each question was sent alone but 14 of 16 changed among 48 other questions, and the changed answers are not wrong. A JSON request came back wrapped in a Markdown code fence, and a JSON schema fixed it. The lesson's nine ideas run in a fixed order in vLLM, shown in the diagram, but are taught in an easier order.
4. QUESTIONS:
   - "14 of the 16 changed when the same questions were sent among 48 others." Changed by how much: a word, or the whole answer?
   - "it began its answer with three backticks ... the same weights, given a JSON schema ..., wrote clean JSON." Does the schema go into the prompt so the model reads it, or does the server do something else?
   - "The boxes stand in the order vLLM 0.35.0 runs them": is this order the same in other engines, and does the order change the answer?
5. MISCONCEPTION: That all three puzzles are about the polar-bear question, or that "the same 16 answers" means 16 repeats of one question.
6. FOLLOW: 4

## 1. Logits and softmax

1. LOST AT: None in the main line (I know logits and softmax from training). In the first aside: "That is many bf16 steps, not section 9's one" points forward to a concept (bf16 steps) not yet explained; skippable.
2. UNEXPLAINED: "the padding in lesson 0" is only recalled by the summary (fine); "tiles ... one GPU core" (hardware lesson names SMs, not "cores"; close enough); "the 152,044 rows outside the top 20" (the figure shows the top 12, and "top 20" appears without saying why 20: it is vLLM's log-probability limit, explained only in the aside); in the aside: "max_logprobs", "bf16 steps", "28 layers" (first mention of the layer count).
3. EXPLAIN BACK: At the end of each decode step the output layer, a 152,064 × 3,584 matrix, multiplies the last position's hidden vector and gives one logit per vocabulary row; 399 rows are spare and never chosen. Softmax turns the logits into probabilities, and only differences between logits matter: a gap of 1.0 means e^1 = 2.72 times as likely, and adding a constant to all changes nothing. The log of a probability is what APIs return as logprobs. At token 146 of the polar-bear answer, "Compact" has 30.4% and the tail outside the top 20 has 11.6%; most steps are far more certain than that.
4. QUESTIONS:
   - "the two programs agree on the most likely token at 354 of the 359 positions" (aside). If they disagree at 5 positions, why did HF reproduce the desk's whole answer? Was HF fed the desk's answer (teacher forcing) rather than generating its own? The aside implies it but a learner would want it said.
   - "152,064 is 1,188 × 128 ... Qwen does not say why it chose it." Does the output layer's size matter to the decode step's cost? (The At-scale aside answers: 7.7% of the bytes read.)
   - "logits in float32" (sources) vs section 9's "The logits leave the model's last matrix product in bf16": which precision does the desk's sampler actually see? Only answered in section 9's aside.
5. MISCONCEPTION: That the desk's reported probabilities (its top-20 logprobs) are the "true" ones; the page uses another program's full logits, which differ by up to 0.75 in log-probability.
6. FOLLOW: 5

## 2. Greedy decoding and sampling

1. LOST AT: "It changed at token 14: "in the Arctic's harsh winters" for greedy's "in the harsh Arctic winters"." (main line). "It" is the seeded answer compared with greedy's, but the sentence before is about when seeds repeat, so "changed" reads at first as "the seeded answer changed between runs", which contradicts "one answer three times". Minor.
2. UNEXPLAINED: "best-of-n, majority vote" (named, not defined; pointed to another page); "Holtzman et al. show in their Figure 4" (a figure the reader cannot see); "beam search" is defined in a clause, fine; in the aside: "hash", "Gumbel noise" (formula given, why it works deferred to Advanced A8), "FlashInfer", "logprobs_mode", "processed log-probabilities".
3. EXPLAIN BACK: Greedy takes the argmax at every step (temperature 0 in OpenAI-compatible APIs); sampling draws each token with its probability, which is like laying the tokens on a 0-to-1 ruler and picking where a uniform random number falls. A seed fixes the random numbers, so the same seed gives the same answer, but only if the same other requests share the pass on the same machine and software. Everything between the logits and the chosen token is the sampler: mask, edits, temperature, cuts and draw. Search (greedy, beam) suits extraction and short facts; sampling suits open-ended text, because greedy tends to loop. Greedy gives the most likely token per step, not the most likely text.
4. QUESTIONS:
   - "A seed repeats an answer only when the same other requests share its pass" : why would other requests affect a draw that depends only on the seed, position and token? Answered later (section 9, and its check aside), but here it is a bare claim.
   - "vLLM uses the fused sampler only when ... none has a seed" (aside). So does sending a seed make my request (and the whole batch) slower? Not measured, says the aside; a learner still wants to know whether it matters.
   - "always taking the top token tends to repeat itself" : does that happen on the 7B too, or only on GPT-2 small? The course measures everything at temperature 0, so are the course's own answers loopy?
5. MISCONCEPTION: That sampling picks among the few top tokens; the page counters it (11.6% of draws at token 146 go outside the top 20), but a reader who skims the ruler figure may still think so. Second candidate: "a seed makes an API call reproducible".
6. FOLLOW: 4

## 3. Temperature

1. LOST AT: None.
2. UNEXPLAINED: "in place" (kernel jargon, harmless); "pass@1", "pass@100" are glossed in the aside; "DeepSeek-R1's card" (a model card: guessable).
3. EXPLAIN BACK: Temperature divides every logit by T before softmax: below 1 the gaps grow and the top tokens gain, above 1 they shrink and the tail gains, and T 0 is defined as greedy. At token 146 the tail outside the top 20 holds 0.14% at T 0.5, 11.6% at T 1 and 83.5% at T 2, because there are 152,044 tail rows, each tiny. A higher temperature makes every unlikely token more likely, mostly noise, so it is paired with cuts. vLLM divides on the GPU per request and skips T 0 and T 1.
4. QUESTIONS:
   - "T = 0 is defined as greedy decoding (no division; the argmax)." Is temperature applied to the logprobs an API returns, or are those always the raw model's? (Only touched in section 2's aside, logprobs_mode.)
   - "0.7 (the 7B's own setting)": why did Qwen choose 0.7 and the cuts it did; is there a principled way to pick T for a task beyond the Codex anecdote?
   - "That is why temperature is almost always paired with the cuts": if the cuts remove the tail anyway, what does T still change inside the kept set?
5. MISCONCEPTION: That temperature changes which token is the most likely (it never changes the ranking; the page implies it but never says it in one sentence).
6. FOLLOW: 5

## 4. Truncation: top-k, top-p and min-p

1. LOST AT: None in the main line. The table's first column mixes a token (146 or 75) with a temperature, and the reader must remember from the paragraph that each column is a rule applied alone; it works.
2. UNEXPLAINED: "llama.cpp ... lesson 9" (glossed in a clause, fine); "Advanced A2"; in the aside: "Triton", "pivot search" (both glossed).
3. EXPLAIN BACK: Truncation keeps some tokens, sets the rest to −∞ and renormalises. Top-k keeps a fixed count, top-p the smallest top set whose probability reaches p, and min-p every token with at least min_p times the top token's probability. Top-k ignores the shape (19 junk tokens at a confident step), top-p adapts but at high temperature keeps tens of thousands, min-p stays small at any temperature because its cut follows the top token. vLLM applies temperature, then min-p, then top-k and top-p together; llama.cpp by default applies temperature last.
4. QUESTIONS:
   - "llama.cpp ..., by default, applies temperature last, so its cuts see T 1": which order is better, and do the same settings then give different text in the two engines? (Deferred to Advanced A2.)
   - "With a high temperature, pair top-p with top-k, or use min-p.": how do I choose k, p and min_p? The page gives the model's defaults but no rule.
   - "top-k first, then top-p on the probabilities of what top-k kept": with the 7B's own settings top-k 20 caps everything, so is the top-p warning only for requests that set no top-k?
5. MISCONCEPTION: That min-p 0.1 keeps tokens above 10% of the total probability (the page warns against it explicitly, which helps).
6. FOLLOW: 4

## 5. Logit processors and repetition penalties

1. LOST AT: "On the desk the whole sampler costs under 1% of a decode step: sampling instead of greedy adds 0.08 ms per output token to 9.72 ms at 1 user and 0.15 ms to 18.11 ms at 64 users, and the penalty about 0.01 and 0.04 ms more" (main line). Two snags: (a) "64 users" is not said to be the closed loop of lesson 0 until the aside, and 18.11 ms does not match anything in my summaries (lesson 0's "2.5 times" is a different measure, also only in the aside); 9.72 here against 9.73 everywhere else is explained only in the Sources line. (b) Adding the numbers given, 0.15 + 0.04 = 0.19 ms on about 18.3 ms is about 1.04%, so "under 1%" does not hold for sampling plus the penalty at 64 users. A careful reader stops here.
2. UNEXPLAINED: "64 users" (closed loop, defined only in the aside); "9.72 ms" versus the course's 9.73 (Sources only); "CTRL paper" (named only); in the aside: "--generation-config vllm", "min_tokens" (glossed), "bad_words", "custom processors", "thinking budget", "reasoning models" (glossed), "CUDA graph" (recalled from the hardware lesson, fine).
3. EXPLAIN BACK: A logit processor edits the logits before temperature and the cuts: logit bias adds a fixed amount, the repetition penalty divides positive logits (multiplies negative ones) of every token already in the prompt or answer, once per token, and frequency and presence penalties subtract per use or once. At token 150 the 7B's own repetition penalty of 1.05 subtracts 1.28 from " Polar"'s logit of 26.875 and flips greedy's word to " Their", which shows the penalty cannot tell a needed repeat from a loop. The model's defaults live in generation_config.json, but the desk applies only what a request sends. The whole sampler adds a small fraction of a millisecond to a decode step. vLLM's order is mask, bias, penalties, temperature, min-p, top-k and top-p, draw.
4. QUESTIONS:
   - "" Polar" had already appeared once in the answer": the prompt contains "polar bears". Is " polar" a different token from " Polar", and is that why the prompt's use does not count? (The rule says the repetition penalty counts the prompt, so a learner will wonder.)
   - "In vLLM both count only the answer's tokens; the repetition penalty also counts the prompt's" (aside): why the difference? It is stated without a reason.
   - "the desk applies only the settings a request sends": on an ordinary vLLM server, does my request silently get repetition 1.05 if I set nothing? (The aside answers yes; the main line suggests the opposite for a reader who skips it.)
5. MISCONCEPTION: That a repetition penalty of 1.05 is a tiny, safe nudge (the page fights it well); second, that the cost is "free" at any batch, when at 64 users sampling plus the penalty is about 1% of a step.
6. FOLLOW: 4

## 6. Constrained decoding

1. LOST AT: "4 ways to start name (the tokens n, na, nam and name; the quote before it came with the previous token, ␣")" (main line). The "␣" symbol is never said to mean a space, and the step-by-step token sequence ({\n, then ␣", then n...) is not shown in the text, so the parenthetical needs the figure. Minor.
2. UNEXPLAINED: "␣" (the space mark; used again in section 9); "<|im_end|>" (glossed here, fine); "pushdown automaton", "stack" (aside, glossed); "xgrammar", "llguidance", "outlines" (aside, named libraries); "context-free grammar" (At-scale aside, not glossed).
3. EXPLAIN BACK: Constrained decoding compiles a JSON schema into a grammar that keeps a state, and before each token it marks, in a bitmask, every token whose characters keep the text completable to valid JSON; every other logit becomes −∞. Without a schema the 7B put 99.71% on a Markdown fence; with it, only 7 opening-brace tokens were allowed at step one, holding 0.0035%, which renormalise to nearly all of the probability, and afterwards the model wrote what it wanted anyway. The number of allowed tokens swings from 1 to 147,124 depending on where the text stands. Filling the mask took microseconds per step on the CPU and did not change the time per token measurably. The mask guarantees the form, not the facts: a required field the text cannot fill gets invented.
4. QUESTIONS:
   - "given a JSON schema ..., wrote clean JSON" with "The schema itself was not in the prompt (vLLM does not add it)" (aside): so how does the model know the field names "name" and "age"? From the prompt's wording? Would a schema with field names the prompt does not mention still give sensible values? (The check aside hints at it.)
   - "a grammar (a set of rules that says which texts are allowed, here built from a JSON schema)": can the same mechanism force other formats (a regex, one of a list of labels)?
   - "All of this is one small schema; larger schemas were not measured." (aside) Does the "microseconds" claim still hold for a big nested schema or at hundreds of requests per step?
5. MISCONCEPTION: That the model "sees" the schema and follows it; the page says the mask does the work and the schema is not in the prompt, but only in an aside.
6. FOLLOW: 4

## 7. Stop conditions

1. LOST AT: None.
2. UNEXPLAINED: "stop_reason" (glossed); "include_stop_str_in_output" (meaning clear from the table); "scheduler" (glossed), "front end" (glossed); token ids 18241, 49840, 82901 (just labels).
3. EXPLAIN BACK: An answer ends on the end token, a stop token id, a stop string or max_tokens, and finish_reason says "stop" for the first three and "length" for the cap, with stop_reason naming which string or id. Token checks happen in the engine's scheduler after every step, which frees the request's place and its KV cache at once. Stop strings are searched in the generated text by the front end, so they can match inside a token (here " Arctic" with its space) and are cut exactly at the string; the engine may run an extra step whose tokens are thrown away. A stop id counts as an answer token but its text is not sent, and it matches only that exact id (" fur", not " Fur" or "fur").
4. QUESTIONS:
   - "Stop strings are text checks: the front end ... searches the new text": why is the text check in the front end rather than in the engine next to the token checks? The reason (the text lives in the front end) is implied, not stated.
   - "The engine may run a step or more for that request before the message arrives": does that wasted work matter at scale, for example many requests with stop strings?
   - "stop, none (the end token, counted as the 359th token)": does max_tokens count the end token too, and does it count the prompt?
5. MISCONCEPTION: That finish_reason "stop" always means the model chose to end (the page corrects it).
6. FOLLOW: 5

## 8. Incremental detokenization

1. LOST AT: None in the main line; the sentence "The text "Polar bears 🐻‍❄️ stay warm." (the polar-bear emoji is four characters: ...)" is a fragment without a verb and reads oddly, but the meaning survives.
2. UNEXPLAINED: "bytes 20 f0 9f" (hexadecimal is only said in the figure's setup; I know it anyway); "replacement character "�"" (clear from context); "event" (the SSE event from lesson 0, fine); "2 on the polar-bear answer" (why two is only in the aside: "P" and "olar"); in the aside: "reasoning or tool parser", "DecodeStream".
3. EXPLAIN BACK: The 7B's tokens are pieces of UTF-8 bytes, so a token can end in the middle of a character; the incremental decoder sends nothing until a character's bytes are complete. In the example, the bear emoji's bytes span three tokens, so the bear appears after the third and the rest of the polar-bear emoji (joiner, snowflake, style mark) over the next four. With a stop string, the front end also holds back the stop string's length minus 1 characters, so the user sees text a little late, never sees a matched stop string, and the first events may be empty. Decoding each token alone gives broken characters; decoding the whole answer each time is correct but costs more.
4. QUESTIONS:
   - "the front end keeps back the stop string's length minus 1 characters": why always hold 5 characters, even when the text's end cannot possibly be the start of "Arctic"? Holding only on a partial match seems enough.
   - "the first event or two of the stream may be empty": do those empty events count in my measured TTFT and ITL (lesson 1's metrics)? The aside answers for vLLM's benchmark client; a learner benchmarking with their own client would want it in the main line.
   - "the screen redraws the bear as a polar bear once they have arrived": is that the client's job, or does the server ever send a partial emoji that later changes?
5. MISCONCEPTION: That one token is one character, so streamed tokens map one-to-one onto visible text.
6. FOLLOW: 4

## 9. Batch invariance

1. LOST AT: "(The runs kept only the top two values, not their tokens; " often" is known to be the top because greedy wrote it, and the second can only be " can", since " spend", 0.875 lower alone, is too far below for a one-step shift.)" (main line). This is a piece of detective reasoning about the data's limits in the middle of the key example; I had to stop, reread, and work out what "one-step shift" means before bf16 steps have been explained (next paragraph). It breaks the flow at the lesson's most important moment.
2. UNEXPLAINED: "bf16 numbers between 16 and 32 are 0.125 apart" (the reason is in the aside, which counts, but the main line asks me to accept it); "core" (hardware lesson calls them SMs; the aside connects them); "split" sums (main line explains, fine); "chunked prefill" (glossed, but "lesson 1, section 6, shows one such step" is not in my lesson 1 summary); "OpenAssistant dataset" (glossed); "reinforcement learning" (named as a use case, not defined; I know it vaguely); "VLLM_BATCH_INVARIANT=1" (glossed); in the aside: "split-K", "tensor-core instruction", "normalisation" (At-scale aside).
3. EXPLAIN BACK: Batch invariance means a request's logits are bit-for-bit the same whatever other requests share its pass, and vLLM's default kernels do not have it. Each logit is a long sum, floating-point addition rounds at each step, and GPU programs choose the order of additions by the batch size, so a different batch can move a bf16 logit by one step (0.125 near 20). That changes nothing unless two tokens are tied or nearly, and then it flips the argmax: at token 201 " can" and " often" were exactly tied alone and 0.125 apart among 64. On the desk 14 of 16 greedy answers changed in other batches, at 14 of 3,601 tokens, all near-ties; the same batch twice gives the same bits. vLLM's batch-invariant mode made all 16 answers identical across five runs, at 3.3 times the time per token at 1 user and 1.9 times at 64.
4. QUESTIONS:
   - "Why the mode costs 3.3 times even at 1 user, where the batch never changes, was not measured": the page admits it; a learner still wants to know whether this is fundamental (the aside's Thinking Machines numbers suggest not).
   - "Among 64, 14 of those tokens were chosen differently ..., 0.4%": does that mean 0.4% of the text changes? The aside says 2,042 of 3,601 positions differ once the answers part; the main line's 0.4% invites the opposite reading.
   - "The same batch, run twice, gives the same bits": the two runs "among 64" differ from each other on 11 of 16 because each step's batch differed. Is there any way to get the same batch twice on a real server, or is "same batch" only possible alone or with batch-invariant kernels?
5. MISCONCEPTION: That batch variance changes only 0.4% of the output text; in fact one flipped token sends the rest of the answer elsewhere (2,042 of 3,601 positions differ, in an aside). Second candidate: that the GPU is "random" (the page counters it).
6. FOLLOW: 3

## Summary for later

1. LOST AT: None; it restates the lesson accurately, and the order line in Formulas matches section 5's aside.
2. UNEXPLAINED: "banned words, custom processors → thinking budget" in the order line (only in section 5's closed aside; a reader who skipped it meets them here for the first time).
3. EXPLAIN BACK: The model outputs a score per vocabulary row; the sampler (mask, edits, temperature, cuts, draw) turns them into one token; stop checks happen on tokens in the engine and on text in the front end; text is streamed only as complete characters; and greedy answers depend on the batch unless batch-invariant kernels are used. The three puzzles are answered by seeds, batch-dependent rounding at near-ties, and the grammar mask.
4. QUESTIONS:
   - "batching many users into one pass is lesson 3" / "why one step for 64 users takes under twice one user's time": answered next lesson, fine.
   - "Batch invariance ... 14 of 3,601 tokens chosen differently": same 0.4% reading as above.
5. MISCONCEPTION: Reading "14 of 3,601 tokens" as the size of the effect on the text.
6. FOLLOW: 5

## The three places most likely to make a newcomer give up

1. Section 9, the token 201 paragraph: the main example of the lesson's hardest idea is interrupted by a parenthetical deduction about which tokens the runs kept, and the reason values move in 0.125 steps arrives a paragraph later (and its explanation only in an aside). This is where the lesson's punchline should be cleanest.
2. Section 5's cost paragraph: a burst of numbers (9.72, 18.11, 0.08, 0.15, 0.01, 0.04) under an undefined "64 users", inconsistent with the course's 9.73 and lesson 0's "2.5 times" except in asides and Sources, and with "under 1%" that the numbers given slightly exceed at 64 users (0.19 ms of about 18.3 ms).
3. Section 6's token counts (7, 4, 3, 1, 147,124, 425) with the unexplained "␣" mark and a token sequence that is only visible in the figure.

Also worth fixing: the opening's "three things the desk did on the same polar-bear question" when two of the three are other prompts, with "16 questions" unintroduced.

## The single change that would help most

Rewrite section 9's token 201 example as a clean three-step story: "alone, ␣can and ␣often were exactly tied (both 19.875) and greedy took the lower id; among 64, the sums ran in another order and ␣often came out one bf16 step (0.125) higher; greedy took it, and the answers parted", with one sentence saying why bf16 values near 20 move in steps of 0.125 (from the aside) and the data-provenance deduction moved to the aside. In the same section, say in the main line that 0.4% counts only the first flipped tokens and that everything after a flip can differ (2,042 of 3,601 positions).
