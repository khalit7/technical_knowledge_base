# Lesson 4 plan: Language ID and rule filters: what each rule drops, rightly and wrongly

Written 2026-12-28 before any run (dc-l4). Numbers marked "run" are filled from the scripts' outputs after the runs.

## Question
Extraction (lesson 3) leaves millions of pages of text, in every language and of every kind. Which simple tests throw out the junk, and what good text do they throw out with it?

## The runs (plan, fixed before running)
- **Text source: trafilatura text of the pool's first 41 WARCs (ix 0 to 40)**, the WARCs whose extraction had finished when the plan was made (the pool's other WARCs were still being extracted on 28 December). Why not WET text: on WET text the rules judge a page by the menus and buttons WET keeps (world README, Surprises: WET keeps 883 pages of WARC 0 after the rules, trafilatura 2,713), so a rule ablation on WET would mostly measure boilerplate. The trafilatura text is what the first pipeline uses.
- **Recipes** (`src/runs/fates.py`, `src/runs/build_recipes.py`): the world's stages 1 and 2 (URL filter, extraction) always on, stages 5 and 6 (exact dedup, MinHash) always on, quality off; only the language and rule stages change, with the world's code unchanged:
  1. `none`: no language ID, no rules (any language).
  2. `lid`: language ID only (English above 0.65).
  3. `gopher`: lid + Gopher repetition + Gopher quality.
  4. `c4`: gopher + C4 without terminal punctuation (FineWeb's setting).
  5. `all`: c4 + FineWeb's rules = the first pipeline's stages 1 to 6 on these 41 WARCs.
  6. `tp`: lid + C4's terminal-punctuation line rule alone (datatrove's C4QualityFilter with every other check off; pages left empty are dropped).
- **Training**: sparrow, 160M tokens (4,882 steps), the world's train.py unchanged; 8 runs: seed 0 of all six, seed 1 of `lid` and `all` (the key pair: no rules against all rules). Recipes smaller than 160M tokens are repeated: the epochs are printed beside every comparison.
- **Measures**: the world's main measure: bits per byte on C4 (100 domains), probability of the right answer on HellaSwag, ARC-Easy, PIQA, SciQ with chance beside; Wikipedia and FineWeb-Edu bits per byte as biased contrasts. The raw recipe `none` is any language while the measures are English: its gap to `lid` is mostly the language, said so.
- **Verdicts**: `lid` against `all` with the pooled spread of their two seeds each (rough with 2 seeds, a factor of about 2); under 3 pooled spreads is "cannot tell". Single-seed recipes get no verdict: their gap is shown in units of the pooled lid/all spread as a guide only, labelled as an assumption.
- **What each family removes**: pages and tokens removed, (a) in chain order (first rule to fire) and (b) alone right after language ID; from the fates files.
- **Wrong drops**: the labeller (Qwen2.5-7B-Instruct, local, card 1, one hold) reads a random sample of each family's drops (first family to fire) and of kept pages, GOOD or JUNK; wrong-drop share with a Wilson 95% interval. The old page's labels (Claude, one WARC, 2026-10) stay in Advanced as dated old labels.
- **Inventing a rule** (FineWeb's method once on our pool): labeller verdicts on a random sample of the `c4` recipe's pages (after Gopher and C4) as the good and bad sets; histograms of six statistics; the threshold where bad pages are denser; the training step is the c4 against all comparison (FineWeb's three rules), since the budget has no ninth run for our own threshold (said on the page).
- **Paper against library**: on our pages, how many pages each of three differences changes: C4 3 sentences / 5 words (paper) against 5 / 3 (datatrove); FineWeb's duplicated-line characters 0.1 (paper) against 0.01 (code); English score >= 0.65 (paper) against > 0.65 (code).

## Core ideas (section headings) and sections
Opening: lesson 3 gave each page its main text (trafilatura); the pool's 41 WARCs as text: N pages, most not English, many not prose. Four real pages with their language scores. Question. "This lesson's 7 core ideas".
1. **Language identification**: a classifier that gives each page a probability per language. fastText lid.176: character n-grams hashed, averaged, one linear layer, softmax. Four pages' scores. Code: the world's language.py.
2. **Language threshold**: keep when P(English) > 0.65; from RefinedWeb, kept by FineWeb. Counts on the pool (WET, lesson 1: top guess English 2,417,482; above 0.65 1,818,214) and on our 41 WARCs. Wrong drops: short, code, maths, mixed. sparrow: none against lid (biased: English measures).
3. **Heuristic filter (rule filter)**: a statistic of a page, a threshold, an action (drop the page, or drop a line); right drop and wrong drop defined; the chain order; one page through the four families.
4. **Gopher rules**: repetition (duplicate lines, paragraphs, n-grams) and quality (word count, word length, symbols, bullets, stop words); one page each rightly and wrongly dropped; shares.
5. **C4 line rules**: line edits and page drops; terminal punctuation, why FineWeb left it off; tp alone: share removed and sparrow.
6. **FineWeb's rules and the histogram method**: three rules (+ the code's fourth); the method run once on our pool.
7. (plain heading) **Paper numbers and library defaults**: three differences, counted on our pages.
8. **Rule-family ablation**: the results table at fixed compute; the token shares; verdicts.
Summary: "You can now", the 7 core ideas, table of families, new terms; still open: the same page twice (lesson 5, Exact deduplication).

## Tempting wrong ideas
- A language score is a quality score (low scores are mostly "no natural text", but short English pages, code and maths also score low).
- Paper thresholds are what the library runs.
- A rule that removes more is a better rule; C4 is good, so its rules are good.
- Rules are neutral (they fall on formats: lists, code, maths, dialects).

## At scale boxes
- LID: FineWeb2 uses GlotLID and per-language thresholds; about 40% of extracted Common Crawl documents met the FineWeb English threshold (FineWeb2 section 3).
- Rules: FineWeb section 3.5: terminal punctuation alone removed about 30% of tokens; their three rules removed about 22% and gave about +1% aggregate.
- Nemotron-CC: skips the rules on its high-quality buckets: MMLU 55.5 to 57.5 at 8B on 1T tokens (Table 7).

## Advanced (t-adv) and labs
Old material (one WARC, M1 Pro, labels by Claude, 2026-10), dated: ef-s6 fastText diagram, model table, threshold widget, disagreement tables; ef-s7 Fig. 3 gate stage and rule table with wrong-drop intervals; ef-s9 line-level animation; ef-s10 URL filters; ef-s13 checklists; root rd-s3 defaults aside; tabs Rule workbench, Label browser, Pipeline lab (URL, LID, rules, labels, mistakes). Also: disputed points (Nemotron-CC skips rules on high-quality data; per-language thresholds; terminal punctuation), the code's fourth FineWeb rule, the threshold notes.

## Terms (where defined)
language identification, lid.176, character n-gram, probability per language, top guess, threshold, wrong drop, right drop, heuristic filter / rule filter, statistic, page-level and line-level rule, chain order, Gopher repetition, Gopher quality, stop word, C4 line rules, terminal punctuation, FineWeb's rules, histogram method, rule-family ablation, library default. From earlier lessons (re-defined in a clause): the pool, WARC, WET, trafilatura, recipe, sparrow, bits per byte, reference set, probability of the right answer, chance, seed spread, cannot tell, epoch, the first pipeline.
