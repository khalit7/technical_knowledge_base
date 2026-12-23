# The running world of the RAG and retrieval course

*wren* is Qwen2.5-7B-Instruct, and its job is to check scientific claims from SciFact against a library of 5,183 abstracts. The world has two sizes: a tiny one that can be worked out by hand, and the full one where every number is measured. Quote numbers from `numbers.json`, never from this page or from memory.

## The tiny world

Eight passages, each one sentence copied word for word from a real SciFact abstract, and three real test claims. The title is shown as the source and goes into wren's prompt; it is **not** scored. Texts, abstract ids and sentence numbers: `tiny.py`.

| Name | What it is about | | Name | What it is about |
|---|---|---|---|---|
| `jail` | self-harm in prisons, women against men | | `placenta` | the mother's risk, not the baby's |
| `needs` | what prisoners need | | `menopause` | body weight, not weight at birth |
| `men` | suicide, men against women | | `twins` | genes and body weight |
| `newborn` | weight at birth and breast cancer | | `gut` | the bacteria of the gut |

| Claim | SciFact | Marked | What it shows |
|---|---|---|---|
| `self-harm`: "The risk of male prisoners harming themselves is ten times that of female prisoners." | contradicted | `jail` | Found by words: BM25 11.168, next `needs` 3.773. Finding it is not enough: the passage says the opposite. |
| `obesity`: "Obesity is determined solely by environmental factors." | contradicted | `twins` | Missed by words, found by meaning: `twins` shares no stem with the claim ("environmental" and "environment" get different stems). BM25 returns only `gut` (5.056); MiniLM puts `twins` first (0.475). |
| `birth-weight`: "Women with a higher birth weight are more likely to develop breast cancer later in life." | supported | `newborn` | A misleading near match: BM25 puts `placenta` first (3.384) and `newborn` fifth (1.919); MiniLM puts it third (0.734, behind `menopause` 0.769 and `placenta` 0.740). The stronger reranker puts it first; the small one leaves it third. |

BM25 here: k1 = 0.9, b = 0.4, idf = ln(1 + (N - df + 0.5) / (df + 0.5)), numerator with (k1 + 1), Lucene's 33 stopwords, Porter stems (NLTK's variant). N = 8, average length exactly 12, so the length part stays easy. Every part of every score is in `out/tiny.json`.

wren with the top 3: on `birth-weight` it answers "Unable" with BM25's three and "Supported by passage 3" with MiniLM's three. On `self-harm` it cannot answer from memory and says "Contradicted" with either list. On `obesity` it is right even from memory, so do not use that claim to show that retrieval helped the answer.

The plane is a projection (principal components of MiniLM's 384 numbers; two keep 53% of the spread, three keep 65%). Distances in it are not the cosines, and the drawing says so.

**Names to avoid**: q, d, k, N, tf, idf and r are notation; do not use them as names. Passages and claims go by the names above in every lesson.

## Words with a fixed meaning

- **marked**: listed in BEIR's relevance file for that claim, that is, an abstract the claim cites. It is *not* always evidence: 112 of the 300 test claims have marked abstracts and no verdict.
- **the 300** / **the 188**: all test claims / the ones with a verdict (124 supported, 64 contradicted). BEIR and MTEB report on the 300. Always say which.
- **no verdict** (112 claims): SciFact found no evidence in the cited abstracts. It does not mean the claim is unanswerable.

## Colours

| Meaning | Variable | | Meaning | Variable |
|---|---|---|---|---|
| the claim | `--c4` | | reranked | `--rgw-rr` (#a8477f light, #de8fbd dark; defined inside `.rgw`) |
| by words | `--c5` | | marked, right | `--good` |
| by meaning | `--c1` | | wrong | `--bad` |
| by both | `--c6` | | | |

A word or a sign always says the same thing as the colour.

## Using it in a lesson

Inline three files, in this order: `world_data.js` (the tiny world with its model scores and wren's answers), `world_engine.js` (`RGE`: stems, BM25, RRF, metrics, prompts, verdicts), `world_draw.js` (`RGW`). No libraries. All classes start with `rgw`, and the colours are the template's own variables.

```js
RGW.draw(el, 'passage', {name:'jail', claim:'self-harm'})              // words shared with the claim are lit
RGW.draw(el, 'claim',   {name:'self-harm', label:true})
RGW.draw(el, 'ranked',  {by:'bm25', claim:'self-harm', cut:3})         // by: bm25 minilm bge qwen3 rrf ce-minilm qwen3-rr
RGW.draw(el, 'index',   {claim:'birth-weight'})
RGW.draw(el, 'plane',   {claim:'obesity', near:3})
RGW.draw(el, 'prompt',  {claim:'self-harm', how:'words'})              // how: memory words meaning
RGW.draw(el, 'answer',  {claim:'birth-weight', how:'meaning'})
```

It draws at the element's width; call it again on resize. `demo.html` shows every kind. More options are in the comment above each function. In Python, `ragw.py` is the loader:

```python
import ragw as W
s = W.scifact()                       # also nfcorpus(), hotpot(), qasper()
r = W.run('scifact', 'rrf-minilm')    # a saved ranking
W.evaluate(...); W.paired(...)        # trec_eval metrics; paired bootstrap interval
```

## Main numbers

nDCG@10 on SciFact, the 300 (all from `retrieval.py` and `rerank.py`):

| Ranking | Ours | Published | Gap |
|---|---|---|---|
| BM25 | .6756 | .6789 (Anserini, one field) | -.003. With the old README's settings we get its .679. BEIR's paper has .665 with title and text as two fields, as Anserini's multifield .6647: that is the +.011. |
| MiniLM | .6451 | .6451 (MTEB) | 0 |
| bge-small | .7127 | .7127 (MTEB) | 0 |
| Qwen3-Embedding-0.6B | .6986 | .6972 (MTEB) | +.001 |
| RRF, BM25 + MiniLM | .7188 | | |
| RRF, BM25 + bge / + Qwen3 | .7224 / .7342 | | |
| BM25, then the small reranker | .6870 | .688 (BEIR) | -.001 |
| BM25, then Qwen3-Reranker-0.6B | .7715 | | old README .764: another BM25 list and only 30 reranked; ours on 30 is .7597 |
| RRF with MiniLM, then Qwen3-Reranker | .7801 | | |

NFCorpus: BM25 .3208 (Anserini .3218), MiniLM .3167, bge .3438, Qwen3 .3639 (MTEB .3671), RRF with Qwen3 .3715. Qwen3's recall@100 was .327 against a published .341, the one gap over .005 there. `gaps.py`: a single space after "Query:" in the instruction gives .3409 and nDCG .3674. That very probably explains it; we could not open MTEB's own code to confirm.

wren, right verdicts out of the 188, same questions, greedy (`answers.py`; its 300 answers in each of the four contexts with passages equal lesson 11's of the evaluation course word for word):

| wren reads | May say "Unable" | Must choose |
|---|---|---|
| nothing (memory) | 106 | 141 |
| BM25 top 3 | 125 | 150 |
| MiniLM top 3 | 123 | not run |
| RRF top 3 | 133 | not run |
| the marked abstracts | 133 | 155 |

Always answering "Supported" scores 124.

## What surprised us

1. **Most of the visible gain is about permission to abstain.** With "Unable" allowed, BM25 passages add 19 of 188 (+.101, interval .021 to .181). When wren must choose, they add 9 (+.048, -.021 to .117), which this test cannot tell from nothing. Never quote 106 to 125 as what wren did not know.
2. **Retrieval breaks answers.** Of the 188, BM25 fixes 40 and breaks 21. Of the 21, 19 turn into "Unable" and 2 into "Contradicted"; in 12 a marked abstract was in the prompt. Texts: `out/answers.json`, "where BM25 hurts wren". Good examples: 533, 1163, 1335 (marked abstract ranked first, wren still says "Unable"), 770 (reads the passage and reverses the verdict). Claim 118 is the subtlest: "reduce resistance" and the passage's "increase susceptibility" are the same thing, wren takes them for opposites and says "Contradicted"; from memory its verdict was right for a wrong reason (it said the risk goes *down*).
3. **What retrieval clearly buys is restraint**: on the 112 claims without a verdict, wren abstains on 40 from memory and 87 with BM25.
4. **A small reranker can make a good list worse**: MiniLM's cross-encoder lowers the hybrid by .032 (.005 to .060) on the 300; on the 188 it goes .858 to .867. The set decides the story.
5. **MiniLM reads 256 tokens** and cuts 3,681 of the 5,183 abstracts. It ties BM25 (-.031, -.068 to .006); bge beats BM25 only just (+.037, .004 to .071).
6. In the tiny world RRF puts passages that both lists hold above one that only one list holds, so on `obesity` it moves `twins` from first to second. Both rerankers prefer `gut` there too.
7. SciFact's marks may have holes: abstract 5487448 is close to claim 1379 (`birth-weight`) and is not marked. Its support is indirect (it measured breast density, and its opening sentence gives no direction), so say "suppose we mark it", never that it is marked wrongly.

## Limits

- One model (7B), one prompt, greedy, bfloat16: answers can depend on the batch size, so keep the script's.
- Verdicts are read from the first words of the answer. A right verdict does not prove that wren used the passage.
- Seconds in `numbers.json` are rough, one run, RTX 5090. The old page's timings are from an Apple M1 Pro: never mix the two.

## Files and steps

Environment: `~/kb_data/rag/venv` (`requirements.in`, `requirements.lock`). Large files: `~/kb_data/rag/world/`. Data, models, revisions, licences and sha256: `sources.json`.

```bash
export OMP_NUM_THREADS=4 TOKENIZERS_PARALLELISM=false; P="nice -n 15 $HOME/kb_data/rag/venv/bin/python -B"
$P fetch.py; export HF_HUB_OFFLINE=1
$P guests.py; $P embed.py; $P retrieve.py; $P rerank.py   # embed, rerank: GPU (rerank_qwen.py is its module)
$P answers.py; $P analyse.py; $P gaps.py; $P tiny.py models                  # answers, gaps, tiny models: GPU
$P build_numbers.py; $P check_world.py
node check_draw.mjs [folder for screenshots]                                 # four widths, light and dark
```

GPU steps run under the `gpu1` lock with `CUDA_VISIBLE_DEVICES=1`, the last one under `bench`. `check_world.py` recomputes the tiny world from the formulas, compares it with `numbers.json` and with the browser's engine, and scores every saved ranking again with trec_eval. Run it after any change here.
