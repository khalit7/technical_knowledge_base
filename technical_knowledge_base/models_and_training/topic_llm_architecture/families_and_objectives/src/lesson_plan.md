# Lesson 11 plan: What a model is trained to predict

Course: the LLM architecture course (plan in the course's decisions file, outside the repo). Lesson 11, rebuilt in place from
Families and objectives (the old Reading tab becomes the Advanced tab, ids kept).

## The question
Every lesson so far trained one way: guess the next token from the ones before. What else can a model be trained to predict,
how does that change the mask and the parts, and why did next-token prediction with a decoder-only model win for generation?

Opening on the world: wren trained four ways on the same 50 million tokens (as in lessons 2 to 4). The causal wren writes; the
masked wren, asked to continue "The dog wanted the bone, so Tim threw the", is poor at it (numbers from judge.py, as_writer
and sentence), yet fills a blank in the middle of a text far better than the causal wren can from the left side alone.

## Core ideas (headings, definition box first)
1. Next-token prediction (causal language modelling): the target at every place is the token after it; the causal mask.
   Toy: "dog bone the" as targets: dog -> bone, bone -> the (and the token after "the"). Mask matrix 3 x 3, lower triangle.
   Targets per text: every token (256 of 256). Tempting wrong idea: drop the mask and the model sees more; wren "leak" runs:
   training loss collapses, under the causal mask it is worse than counting tokens.
2. Masked language modelling (BERT): hide some tokens, predict them from both sides; mask matrix full; 15%, 80/10/10.
   Toy: "dog [MASK] the", target "bone" at place 2 only. Targets per text: about 38 of 256. Wren: fill-in a blank both sides
   against the causal wren's left side; as a writer it is poor.
3. The prefix LM: one stack, both ways over the prefix, causal after; loss only after the split. Mask drawn for a prefix of 2.
   Wren: second-half loss against causal, at the same tokens (it saw fewer targets).
4. The encoder-decoder and cross-attention: encoder both ways, decoder causal plus cross-attention; by hand on the toy:
   decoder "the" (1, 0) against encoder "dog" (0, 2), "bone" (2, 0): scores 0, 2, weights 0.119, 0.881, brings back (1.762, 0.238).
   The rectangle mask: every decoder token reads every encoder token. The encoder's keys and values are computed once.
5. Span corruption (T5): spans replaced by one sentinel each, the decoder writes sentinel + span. Toy: "dog bone the" with "bone"
   hidden: encoder reads "dog <X> the", decoder writes "<X> bone <Y>". Targets per text: 52 (38 hidden + 14 sentinels).
   Then the four compared on wren (one table) and why next-token prediction won for generation: every token a target; the
   model generates the way it was trained; the cache (inference course); one stack; published (Wang et al. 2022: causal
   decoder best zero-shot after plain pretraining; T5 Table 2: encoder-decoder best after fine-tuning).
6. Multi-token prediction: one more output that guesses the token after next. DeepSeek-V3's sequential module (told t+1).
   Toy: at "dog", targets "bone" and "the". Wren: main loss at equal tokens and at equal compute (clm_eq); the module as a draft
   (agreement with the main model's next guess) -> speculative decoding (inference lesson 10). Gloeckle: small models lose.
7. What the objective makes the vectors hold (What this part does once trained): linear probes on the stream after each block of
   causal and masked wren and an untrained control: the current token, the next, the previous, the position. Published:
   Voita, Sennrich and Titov 2019 (1909.01380): LM loses the token's identity going up; MLM loses it then rebuilds it at the top.
   Print only what holds on our runs.

## Numbers: where each comes from
- Toy numbers: by hand, the same toy as lesson 0 (rows the (1,0), dog (0,2), bone (2,0)); src/lesson11/toy.py checks them.
- Wren: src/lesson11/train_wren.py (3 seeds per objective, 50M tokens), judge.py, probe.py; outputs in src/lesson11/out/.
- Published: BERT 1810.04805 (15%, 80/10/10, Table 5 SQuAD 87.9 vs 77.8 left-to-right, via the old page and BERT paper page);
  T5 1910.10683 (Table 2 as on the old page and the T5 paper page; span corruption 15%, mean span 3);
  Gloeckle et al. 2404.19737; DeepSeek-V3 2412.19437 section 2.2 (D = 1, lambda 0.3 then 0.1, acceptance 85% to 90%, 1.8x TPS);
  Wang et al. 2204.05832; Voita et al. 1909.01380.

## In an LLM boxes
After 1 (all chat models are trained this way first; the LLM training course's pretraining lesson), after 2 (encoders still
serve embeddings, classification, rerankers: ModernBERT), after 4/5 (Whisper, T5Gemma), after 6 (DeepSeek-V3 MTP).

## Summary for later; what is still broken
Summary table of the objectives with targets per text and mask; still open: we looked at what the vectors hold with a probe,
but readable is not used; lesson 12, Opening up a trained model, does it properly.

## To Advanced
The old Reading tab whole (A0 to A10): the six families, masks in code, the leak on the old tiny GPT, encoders since BERT,
encoder-decoder details, prefix LM and UL2, MTP details and the parameter bill, diffusion LMs (all of it), choosing, depth.

## Terms and symbols (where defined)
objective (opening), target, causal mask (s1, recalled), mask matrix (s1), leak (s1), [MASK] (s2), bidirectional (s2),
encoder (s2), prefix (s3), decoder (s4), cross-attention (s4), sentinel (s5), span (s5), multi-token prediction (s6),
draft (s6), linear probe (s7), loss (recalled, s1), nats (recalled).
