# Lesson 2 (sampling_and_decoding), expert review v4, 2026-12-20 (round 4: changes only)

## Errors
1. **Section 8: "a client that timed only events carrying text would see one longer gap where the held text arrives"**. The stop-string hold is a rolling 5-character window (detokenizer.py:207-222). Once the answer is longer than 5 characters, each token releases older text. My simulation on the desk's polar answer (expert_l2/holdback_v4.py) gives empty events at tokens 1 and 2 only ("P", "olar"). A text-only client sees its **first token later** (about two decode steps), not a longer gap mid-stream. Fix: "...would see its first token later, by the tokens before the answer passes 5 characters (2 here)."
2. **Section 2: "a reshaping and cuts that make the unlikely tokens less likely or drop them"**. Temperature above 1 makes unlikely tokens *more* likely (section 3). Fix: "a reshaping that makes the distribution sharper or flatter (section 3) and cuts that drop unlikely tokens (section 4)".

## Doubtful but defensible
- **Section 9: "copied to 32-bit floats for the sampler"**. The logits are bf16: `_apply_head` uses the model dtype, the desk has no head_dtype override, and the log shows `w=bfloat16`. But the float32 copy (sampler.py:239) is made only when a request in the batch needs logit processing (sampler.py:235; states.py:67-72 is False at temperature 0). In section 9's greedy runs the argmax kernel (gumbel.py:333) and the logprob kernel convert each bf16 value as they read it. Suggest "converted to 32-bit floats only inside the sampler".
- **Section 8: "one event per token"**. This is true on the desk, which has no reasoning or tool parser (stream_processor.py:94 sends `content=""`). With a parser, `parse_delta` may return None and the event is skipped (serving.py:766-775).

## Checked and correct
- **Repetition penalty**: applied once per token whether it is in the prompt or the answer (penalties.py:161-175). The frequency penalty counts occurrences. Not shift-invariant: correct.
- **vLLM's benchmark**: it counts `content == ""` chunks without `role` and adds an ITL for each (endpoint_request_func.py:404-419).
- **Stop strings**: `check_stop_strings` searches only `output_text`, the generated text (detokenizer.py:183, 371).
- **Token ids**: " Fur" 49840 is token 23, "fur" 82901 token 26 and " fur" 18241 token 38.
- **Numbers**:
  - 64 / 18.11490 = 3,533.0.
  - TPOT is 9.7203 against 18.1149 (1.86 times, matching the teaser).
  - Schema runs: 9.715 and 11.894; without a schema: 9.719 and 11.811.
  - Between the two runs among 64: 11 answers differ. First differences: 41; gaps of 0 in 25; the largest gap 0.25.
- **Grammar mask**: gpu/model_runner.py (about line 1774) applies it before the sampler, so "a separate stage" is right. The server's venv_fast files are byte-identical to the ones checked.
- **Hardware lesson 2** ("Inside a GPU") names streaming multiprocessors (170 on the 5090) and split-K.
- **Holtzman et al.**: Figure 4 is the repetition feedback loop; the page's input file, section 4.3, cites it.
- **Also correct**: the schema wording, the TPOT header, the batch-membership answer, and Thinking Machines' 26, 55 and 42 s.
