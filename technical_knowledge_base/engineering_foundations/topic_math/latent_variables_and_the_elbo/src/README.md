# src: Latent variables and the ELBO (lesson 20)

Ids `lv-` (Reading), `la-`, `vi-*`, `el-*`, stages `stg-hero`, `stg-cavi`, `stg-vae` (Advanced; they keep the anchors of the variational page), shared classes `pz-`, storage key `latent-tab`. Plan: `lesson_plan.md`. Figure ideas: `viz_ideas.md`.

- **Build**: `bash src/build.sh`: `parts/`, the course's world scripts (`../../src/world`), maths as `$...$` and printed code in the new parts (`page_text.py`), LaTeX in the Advanced parts (`tex2mathml.mjs`), links (`{{text|url}}`).
- **Numbers**: `CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=4 python -B compute.py` (torch, numpy, CPU, about two minutes; needs the course's stories, not its weights) writes `out/numbers.json`, `out/blocks.json` (the printed code of `build_it.py` with its real output) and `parts/22_js_lv_data.js`. `stories.py` counts the words of each story; `kinds.py` describes the two kinds that EM finds. The gap of the MNIST VAE is not rerun: `inputs/vae.json`, made by `inputs/vae_gap.py`.
- **Checks**: `python -B src/check_numbers.py` (arithmetic chains, numbers, claims, the printed code rerun); `node src/check_stages.mjs [shots dir]` (nine steppers, the browser's EM and bound against `out/numbers.json`, the free guess, the Advanced widget and optimiser, anchors).

## Built as lesson 20 (2026-12-22)
- **Reading time** (audit_pages.mjs, 230 words a minute): Reading 35 min plus 9 closed (35.4 and 8.8); Advanced 20 plus 2; Further reading 2. Nine ideas with one figure each and a build.
- **Advanced** holds sections 1 to 4, the VAE half of 6, derivation D1 (now A6), the pointers of 8 and the first five mistakes of the variational page, plus its ELBO widget, its optimiser card and three stages. Repaired there: a weight on the KL of 1 or more still gives a bound; the importance-weighted values come from 400,000 repeats or more; autoregressive flows are no longer said to repair model B (a mixture of two Gaussians brings its gap from 0.712 to 0.019, new); each MNIST number names its set of images. log is written ln, and N(mean, variance) also in the figures.
- **Left there** for lesson 21: section 5 (lesson 19 has it), D2 to D8, the diffusion stage, the schedule widget, the last six mistakes, and the dated systems table (most of its rows are diffusion systems).
- **Ledger**: 283 units (`make_ledger.py`, `rekey.json`; the variational page's ids kept): depth 195, fat 42, owned 46, problems 0. The fat ones were read: headings, wind-up questions and notes on how to read the old page.
- **Choices**: the letters switch once, in the opening (p the model, q the guess). Prior, guess and evidence are all 1/2 in the one-word example, and section 2 says so; the split into a fit and the KL to the prior is section 5, on "sat", and comes back on the small Gaussian in section 9. EM ends at 0.257 and 0.743, not at the moods' 1/4 and 3/4, and the lesson says why. The example that breaks the bound below weight 1 uses the posterior as the guess (-1.368 against -1.931), because the lesson's poor guess does not break it. EM on the 19,791 stories finds the same small kind from five random starts (14.3%). It is not "the stories told in the present tense", as its top ten words suggest and as the first draft said: `kinds.py` counts 21 verb pairs outside quotation marks, and only 37% of the kind is mainly in the present tense (though 1,049 of the 1,051 such stories are in it). The page tells this as a warning.
- **Two poor guesses**: the Reading tab uses N(0.9, 0.3) (bound -2.203, gap 0.272; `lesson` in `out/numbers.json`), so that no two numbers near each other are the same and the rounded sums close; the training step's draw, -1.3, was chosen for the same reason. The Advanced tab, its widget and the world's `small_gaussian` numbers keep N(0.5, 0.25) (-3.169, 1.238), and the Advanced tab's first lines say so.
- **The stuck start** (0.3, 0.2, 0.5) and (0.2, 0.3, 0.5): stuck in exact arithmetic. On a computer rounding errors free it after about 45 rounds, so `check_numbers.py` tests one round.
- **Known**: `verify_layout.mjs` reports only the buddy's `kb_index.json` fetch on `file://`, as on every page opened from disk.

### Review rounds and scores (reports in `review/`)
| Section (score out of 5) | Round 1 | Round 2 | Round 3 | Round 4 | Round 5 |
|---|---|---|---|---|---|
| Opening | 5 | 5 | | | |
| 1 Latent variable | 5 | 5 | | | |
| 2 Posterior | 5 | 4 | | | |
| 3 EM | 4 | 4 | | | |
| 4 ELBO | 4 | 4 | 3.5 | 4 | |
| 5 Two parts of the ELBO | | | (part of 4) | 4 | |
| 6 Why EM climbs | 4 | 4 | 4 | | |
| 7 Continuous latent variable | 3 | 3 | 3 | 3 | 4 |
| 8 Multivariate Gaussian | 3 | 3 | 3 | 4 | |
| 9 VAE loss | 3 | 3 | 4 | | 4 |
| Build it | 4 | 4 | | | 4 |
| Summary | 5 | 4 | | | |
| Interview | 3 | (with the summary) | | | |

Expert, round 1: the maths and the worked numbers hold; one false empirical claim (the kind that EM finds in Build it), four sentences to repair and five doubtful points, all taken.

Changes after round 1: section 6 gives ln of a normal height before any drawing, so each number of sections 6 and 8 can be worked out; section 4 says why one divides by the guess and why ln comes first; section 7 derives the KL in two lines; section 8 works out its example in steps; section 2 says why drawing from the prior fails. To stay within 35 minutes, the closed form of the evidence, the sum -32.732 and the wobble of block 4 moved into closed asides.

Expert, round 2: no wrong formula or number; two sentences to repair (what an average of a few draws is right for; words counted with punctuation) and two doubtful points.

Changes after round 2: the split into a fit and the KL to the prior stands at the end of section 4, on "sat" with two moods; section 5 shows a refit that lowers the evidence (`dip` in `out/numbers.json`: the final tables with the guess 0.9); section 6 works one draw, z = 1, for the height, the strips and the bound; section 7 shows why the average of z squared is mean squared + variance; section 8 has one topic per heading and says how a rebuilt picture gets a probability. Moved to closed asides: the weight hidden by 784 pixels or by a plain squared error, 0.36 and 0.51, 0.743 against 0.75. Cut: Stable Diffusion's weight, the poor guess at half the weight.

Round 3 read sections 4 to 8 (by their old numbers; the table uses the present ones, where they are 4 to 9). Expert, round 3: no wrong formula or number, one false sentence (why p(sat | mood) equals the posterior) and four doubtful points.

Changes after round 3: section 4 became two sections, with a new figure of the two KLs; the Reading tab has its own poor guess N(0.9, 0.3), with the draw 0.5; the leaning cloud's numbers, the falling evidence, "ln first", the direction of the KL and the stuck start are closed asides. Cut from the page: that adding 0.1 to every count makes EM climb ln p plus a small reward for tables without zeros.

Round 4 read sections 4, 5, 7 and 8 closely. Expert, round 4: nothing wrong in the changed passages, four points of wording.

Changes after round 4: section 7 finds 1.2 and 0.2 in the main line with one slope, 5 x (z - 1.2), and has fewer decimals; section 5 writes the reconstruction out once and uses that name; section 4's main line says why ln comes first. To make room, the hint for `em_round`, what `tiny` and `stories.py` are for, and the counts of the small kind of story are closed asides. Cut: that a reported ELBO in nats is a floor for ln p(x), how large the wobble of block 4 is (still checked), that four other starts gave the same split (still checked).

Round 5 read sections 7 and 9 and Build it closely: all at 4, and the lesson passed. Expert, round 5: one missing condition (ln of the average of a few draws is too low on average, not always), three points of wording.

Polish after round 5: section 8 writes out ln q and ln p before it averages them; section 7 shows the chain rule and says why the posterior is a normal; a closed aside in section 9 says why the codes of all pictures fill the prior, and that holes can remain. To make room, section 6's paragraph on a guess that is only near the posterior is in the aside with the example, "You can now" is shorter, and the 8 of 16 unused numbers of the Autoencoders page are not quoted any more.
