# Lesson 0 plan: Start here, raw crawl text against a cleaned set, same model

Written 2027-01-01 before the HTML (brief_l0.txt; decisions.md row 0). The page stays "Topic: data-curation-and-datasets" (pages.json title); the h1 keeps that title and the place line under it says "Lesson 0 of the course ...: Start here".

## The question
Does cleaning web text buy a better model at the same compute, and how would you even know?

## Opening (Start here)
- Where we are: the first lesson; nothing assumed beyond training a model in PyTorch.
- The problem on the world: five real pages of the raw pool (WARC 0), short, harmless, masked (src/lesson0/l0_pages.json): French Apache docs (language ID), a menu page (duplicate lines), a cookie notice that is a copy (exact dedup), a forum question and a how-to (kept). Of the 1,183 raw-pool pages in WARC 0, the first pipeline without quality keeps 151.
- End: say what curation is, name its stages, run and read a fixed-compute comparison, know where each step is taught.
- Core ideas (7): 1 Data curation, 2 The curation pipeline, 3 Recipe, 4 Data ablation at fixed compute, 5 Bits per byte, 6 Accuracy against chance, 7 Seed noise and "cannot tell".

## Sections (named headings, a definition box first)
1. Data curation: what does a raw crawl hold? Worked: the five pages, counts 761 / 251 / 12 / 6 / 2 / 151 of 1,183. Visual: the five pages as cards with their fate. Wrong idea: "the web is mostly text you want". Recap.
2. The curation pipeline: seven stages, cheapest first. Worked: the world's funnel on 200 WARCs (DCW funnel, first): 5,560,312 HTML pages to 648,142 after stage 6 and 64,814 after stage 7; each stage one line, its lesson named. Visual: DCW.draw funnel. Wrong idea: "one big filter". Recap.
3. Recipe: what a pipeline keeps. Define; the recipes of this lesson: raw pool (any language, 6%, 441.4M tokens), first pipeline without quality (522.8M), FineWeb rows (474.9M); on WET text: raw pool on WET text (1,290.1M), first pipeline without quality on WET text (294.0M). Small table (names exactly as the world README). Visual: a doc drawing (extraction) to show what "trafilatura's text" and "WET text" are.
4. Data ablation at fixed compute: same sparrow (60,060,800 weights), same 160M tokens (4,882 steps), same settings, only the recipe differs. Epochs under 1 for every recipe here (0.12 to 0.54). Slogan: better data trains a better model at the same cost. Lesson 2 owns it.
5. Bits per byte: one clause of meaning, lower is better, measured on C4 100 domains (main), Wikipedia and FineWeb-Edu contrasts (biased). Lesson 1 owns it. Visual: DCW metric bpb_c4_domains for raw, first_noqual, fineweb.
6. Accuracy against chance: four tests (HellaSwag, ARC-Easy, PIQA, SciQ), chance 0.25 / 0.25 / 0.5 / 0.25; tiny numbers near chance at sparrow's size. Lesson 2 owns.
7. Seed noise and "cannot tell": seed; spread; pooled spread, never below the course's floor (FineWeb rows' 3 seeds: C4 0.0114; HellaSwag 0.0015, ARC-Easy 0.0041, PIQA 0.0033, SciQ 0.0053); under 3 is cannot tell. Lesson 2 owns.
Then "The answer: raw against cleaned, same sparrow" (not a new idea: the result). One table: raw pool vs first pipeline without quality vs FineWeb rows (trafilatura), verdicts in spreads with the spread used; the WET pair below it. Language part of the gap (761 of 1,183 in WARC 0 removed as not English; pool: 1,969,636 English of 5,263,137 with text). Raw pool SciQ 0.203 below chance. First pipeline without quality vs FineWeb rows: cannot tell on 4 of 5, SciQ 4.4 (ours higher).
At scale box: RefinedWeb Table 4 (TII, 1B at 27B tokens, one run each: 52.7 / 54.3 / 56.2), DCLM's fixed-recipe benchmark (7B on 2.6T, MMLU 63.7 against MAP-Neo 57.1 with 40% less compute).
Three tempting wrong ideas (facts_a lesson 0): cleaner by eye (FineWeb 2013-48 global dedup: lesson 6), more removed (RefinedWeb Table 5: lesson 4, and lessons 7 and 8), Wikipedia perplexity as the metric (The Pile section 4: lesson 2).

## The course (after the lesson's answer)
- The pipeline on one picture: old Fig. 1 stg-pipe, steps linked to lessons by current title, numbers labelled (one WARC, datatrove 0.10.1, Apple M1 Pro, October 2026).
- The course list: src/lesson0/make_course.py writes parts/20_read_v_course.html from one list (parts, questions) and each lesson's header time.
- How to read the course: the running world (slice: lesson 1; sparrow: lesson 2; bits per byte: lesson 1; the four tests: lesson 2; the noise rule: lesson 2), each one clause.
- Where the course stops: LLM training lessons 7 and 8; Evaluation lesson 4; PyTorch Dataset and DataLoader; Topic: benchmarks.
- Lesson 20 is read last (plain text until it is published).

## Summary for later
Numbered core ideas, the result table in one line each, new terms, what is still open (which step bought what? lesson 1 opens the material).

## What goes where
- Advanced: A1 the runs in full (every seed, the probability of the right answer as a secondary number), A2 the published counterparts in detail (RefinedWeb Tables 4 and 5, Gopher A5, DCLM, FineWeb-Edu, the 2025 to 2026 part, disputed), A3 how the old map page's pieces were placed (Fig. 3 page stepper and the old running example kept here; old sections' sentences no lesson holds), A4 the old Mixing lab's check-yourself block (static).
- Labs kept: Pipeline lab (run0, one WARC, M1 Pro), Post-training data lab. Leave: Dedup lab (lessons 5 and 6), Quality lab (lessons 7 and 8), Mixing lab (lessons 11 to 13; mx-s7 into Advanced), Tool map (lesson 20).

## Terms and symbols (where each is shown, named, defined)
crawl, Common Crawl, page, WARC, WET text, trafilatura, the pool, raw pool, data curation, pipeline, stage, URL filter, extraction, language ID, rule filters, exact dedup, near-duplicate (MinHash) dedup, quality top 10%, recipe, first pipeline, first pipeline without quality, FineWeb rows, token, sparrow, fixed compute, epoch, data ablation, reference set, bits per byte, C4 100 domains, test, accuracy, chance, seed, spread, pooled spread, cannot tell. All in src/terms.json with the defining phrase.
