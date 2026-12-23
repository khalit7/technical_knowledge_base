# Visualisation ideas: Caching

## Lesson 12 (2026-12-23), all 2D
- Two requests and two servers as four columns, one arrow per recorded command, with what each server holds on top: used for the delete before COMMIT, the stale set and the ticket, so the reader learns the drawing once. The time in which a request holds an unsaved answer is a thick bar.
- LRU by hand in three boxes (stepper). 17 requests as a table of rows, LRU beside LFU, because the two walks must be compared line by line.
- Static: the two answers of the puzzle, who asks for lists, a hit and a miss as trips, misses at five hit rates, 200 squares for the stampede.
- Not made: a slider for the TTL (the text says it in one line) and a 3D stage (depth carries nothing here).

The question the page keeps returning to: which copy is a reader seeing, and what did keeping it cost or save? Scored 1 to 5 on teaching value (T), faithfulness to real data (F), cost (C, 5 = cheap). Built ones first.

| Idea | T | F | C | Placement | Data | Notes |
|---|---|---|---|---|---|---|
| Stale-set race replayed from real trials: reader and writer lanes on a millisecond axis drawn to scale, the reader's pause as a bar, cache and Postgres state as counters, a caption per event; toggle delete on write / lease / versioned keys / delayed double delete on the same trial (same seeded delays) | 5 | 5 | 3 | Reading section 3 (the before/after animation) | `m_race.py`: two Python clients, Postgres 16.2 and Redis 8.8, 400 trials per strategy, timestamps recorded | The suggested animation. The same trial number has the same delays under every strategy, so the fix is seen on one input. Results table: 56.8%, 7.5%, 0, 0, 36% stale. |
| Cache lab: workload, policy, cache size, two miss costs; hit ratio, cost-weighted hit ratio, backend time, keys held; all policies by size, bars at the chosen size | 5 | 5 | 3 | Tab | `m_evict.py` (94 real Redis runs), `m_sim.py` (exact LRU, LFU, FIFO, OPT, GreedyDual), `m_pg.py` (miss costs) | Shows GreedyDual: worst hit ratio, most work saved. Defaults reproduce nothing published; every point is a measurement here. |
| Threshold lab: model, dataset, threshold, true-match share, call and wrong-answer cost; served, wrong among served, value per 1,000 queries; nearest-neighbour view with unlabelled matches shown | 5 | 5 | 4 | Tab | `m_sem.py`: QQP validation (40,430 pairs), PAWS test (8,000), all-MiniLM-L6-v2 and bge-small-en-v1.5 | Mixing measured TPR/FPR with a chosen prior is labelled; the costs are illustrative inputs. |
| Skew of one real Wikipedia hour: share of views against share of pages (log x), and rank-frequency with the Zipf fit | 4 | 5 | 4 | Reading 1 | `m_skew.py`, `m_skew6.py` | Real access counts; the hour-to-hour overlap number comes from six hours. |
| Hit ratio by policy and size inline, per workload, with OPT and exact LRU dashed | 4 | 5 | 4 | Reading 5 | same as the lab | The findings list under it is computed from the runs, so prose cannot drift from data. |
| Cache-layer ladder on a log scale with "what a hit avoids" rows greyed | 4 | 4 | 4 | Reading 2 | `m_layers.py`, `m_pg.py`, SWE Numbers to know, Cloudflare | Mixes measured and sourced rows; each row names its source. |
| KV cache calculator: model, context, conversations; bytes per token from config.json | 4 | 5 | 5 | Reading 10 | `inputs/cfg/*.json`, `kv.json` | Reproduces the old page's 320 KiB and 40 GiB independently. |
| Prompt-caching break-even calculator with cost curves | 4 | 5 | 5 | Reading 11 | `prices.json` (docs read 2026-10-05) | Carries the 1.28-use correction; Gemini storage included. |
| Semantic curves (TPR and FPR by threshold) per model and dataset; hand-written pairs table | 4 | 5 | 5 | Reading 12 | `m_sem.py` | Hand pairs are illustrative inputs with measured similarities. |
| Materialised view, Memoize and prewarm tables | 3 | 5 | 5 | Reading 8 | `m_pg.py` | Tables, not charts: few numbers each. |

Added 2026-10-24 (teaching-contract rebuild): hero diagram of every copy (static, structure); patterns toggle (type 3, five designs on one layout); hit-rate slider (one parameter, the cold-cache crossing); jitter slider (one parameter, derived); stampede toggle of end states (ported model, counts 60/1/1/1 checked). The Threshold lab moved inline into section 12.

Rejected or not built:
- A stepped stampede animation: the end states (requests strip and queries in flight) carry the comparison; a toggle was chosen over a stepper.
- A prompt-layout animation (timestamp first against static first): built on ML system design, section 6; linked.
- An LRU/LFU eviction animation of a toy cache: the concept is on Capacity planning; the measured curves teach the comparison on real traffic.
- A replica-lag fill experiment with a real Postgres replica: the window is the same shape as the stale set and Facebook's remote-marker text describes it; Scaling a database owns replicas.
- Running a real LLM provider to measure prompt caching: needs keys and money; the arithmetic is exact from published prices and the OpenAI guide states the same 1.35 against 2.00.
- A CDN or nginx cache measurement: Capacity planning owns CDNs; a laptop cannot show edge latency.

What the methodology lacked for this page: guidance for experiments whose rates depend on chosen timings (the race). Rule used: report the counts with the timing distribution, say the share is a property of the forced timings, and make the claim about the zeros, not the percentages.

Added 2026-11-06 (split layout and 3D rollout): Fig. 1 hero as a 3D stage (two towers of copies, a request falling through; replaces the static 2D hero); Fig. 2 the stale-set race as a 3D stage (four parties, one step per recorded event, flows on each message's path; replaces the 2D timeline animation, its captions now step lists); Fig. 3 LRU against LFU on the same 17 requests, four keys each (new; three of the real hour's top pages, a scan of four one-off pages; the order illustrative). The earlier rejection of "an LRU/LFU eviction animation of a toy cache" no longer holds: this page now owns eviction (OWNERS.md) and Capacity planning no longer draws it.
Rejected 2026-11-06: a 3D prompt-cache stage (Context engineering's Fig. 2 draws the cached prefix and its bill per call; KV and prefix caching are owned by the inference pages); 3D for the patterns, the stampede, the ladder, the skew and the threshold curves (flat by nature: three-box diagrams, timelines, log axes, curves); an invalidation fan-out stage of Facebook's mcsqueal (only one published number, 4%, to drive it; it would be mostly illustrative).

2026-11-19: Fig. 2 (the stale-set race): 3D stage `stg-race` redrawn flat as `rd-race-card` (`36_js_race.js`, RD.anim, same 5 or 6 steps per strategy and toggle): a sequence diagram, Reader, Redis, Postgres and Writer as columns, one row per recorded event with its timestamp, the reader's pause as a bar, each store's value under its name, the outcome. Why: four parties exchanging messages over time is a sequence diagram; depth carried nothing.
