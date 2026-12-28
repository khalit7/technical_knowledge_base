# Lesson 3 plan: Extraction, from a page's HTML to its main text (2026-12-28, dc-l3)

Course: `~/kb_data/data/review_work/decisions.md`, lesson 3. Folder rebuilt in place (`extraction_and_filtering/`); old sections that are not extraction go unchanged into Advanced under headings naming lesson 4 or 10.

## The question
Lesson 1 left a puzzle: the WET text of one page (teachinghow2s.com, "Meetings", doc 11998, WARC 0) has 93 lines, of which 20 are the page. How does a program, given only the HTML, find the page's own text, and what does that change in the data and in sparrow?

## Core ideas (headings "Name: the plain question", one-line definition box first)
1. **DOM tree**: the HTML parsed into a tree of elements; text sits in the leaves, and the menu, the page and the footer are different branches.
2. **Boilerplate removal** (main-content extraction): decide, branch by branch, which text is the page; evidence is names (tags, class and id), text statistics (length, link density) and position. WET's converter decides nothing.
3. **trafilatura**: a cascade: clean the tree, look for the main block by name, fall back to collecting paragraphs, take a second opinion (readability), output one line per block. Shown running once, whole, on the puzzle page, with the numbers of each step (src/lesson/l3_page.py).
4. **resiliparse**: one pass of rules over names in compiled code; about 20x faster; on the puzzle page one class name ("previous") on the wrapper deletes the whole page. Shown on the same page; the three outputs line by line.
5. **Token yield and overlap**: at pool scale (the N WARCs that all three extractions cover), pages and sparrow tokens each extractor's text keeps after the same stages 2 to 4, and how much the kept page sets overlap; FineWeb's rows of WARC 0 (545 against 2,417).
6. **Linearisation**: writing the kept blocks as lines of text; where code indentation, formulas and tables are lost; old page measurements as dated (M1 Pro, Oct 2026) plus a check on our pool.
7. **Extraction ablation**: sparrow trained on each extractor's text at fixed compute (160M tokens), 2 seeds each, verdicts with pooled spreads.
Plain sections (no standard name): "The same page, three ways" (inside 4), "Cost: what extraction takes" (time per page, the pool's extraction hours), "What extraction cannot fix" (the rule filters of lesson 4 judge what is left).

## Opening
Where we are (lesson 1: crawl, WARC/WAT/WET, boilerplate; lesson 2: data ablation, bits per byte on C4, probability of the right answer, seed noise and pooled spreads, "cannot tell"). The problem: the 93 lines again (figure: the WET lines marked by kind, from lesson 1's own marks). What you can do at the end. Core ideas list. You need: lessons 1 and 2.

## Sections (each: question, worked instance with numbers, plain idea, code that ran, tempting wrong idea, optional check, recap)
1. DOM tree. Worked instance: the puzzle page's tree (body: cookie bar, header with two navs, div.previous holding the page, footer). Numbers: 381 elements, 4,505 characters of text (whitespace collapsed), WET 93 lines. Wrong idea: "HTML is text with tags you strip"; the WET converter does exactly that. Visual: the block tree drawn from l3_page.json, branches coloured by lesson 1's kinds.
2. Boilerplate removal. Three kinds of evidence on the page's own branches: names (nav, footer, class "nav-sm__menu"), link density (the side menu: all links), position. Definition of link density. Wrong idea: "a length rule is enough" (lesson 1's check). Visual: the same tree with evidence labels.
3. trafilatura on the puzzle page, step by step (stepper, 7 steps, numbers from l3_page.json): parse 381 elements; clean deletes 2 nav, 1 footer, 17 figure, 4 button ... (50 kinds), 141 left, 3,210 chars; convert tags, 120; main block: none of the 5 name patterns matches; fallback collects paragraphs anywhere (headings are not collected: this is why the step headings are lost), 2,592 chars; second opinion readability 2,452 chars, own kept (rule: switch only if the other is more than twice as long, among others); too-short and duplicate checks; output 16 lines, 2,578 chars. The code that ran: pipeline/extract.py's html_to_text (8 lines). Numbered steps in text. Wrong idea: "trafilatura understands the page"; it matches names and counts.
4. resiliparse and the page three ways. DCLM's call (extract_plain_text(html, main_content=True)). On this page: 1 line, the cookie notice; renaming the class "previous" gives 2,937 chars. Side by side table by kind: lines kept per kind (WET 93, trafilatura 16: cookie 1, page 13, links 2; resiliparse 1). Wrong idea: "the faster extractor is a cheaper version of the same answer".
5. Token yield and overlap. The N WARCs; per extractor: pages in, pages with text, English, after rules, sparrow tokens; Venn of kept doc ids; FineWeb rows of the N WARCs and of WARC 0: kept by each. Literature: 2602.19548 (39% of pages under more than one extractor), Nemotron-CC Table 1 (jusText 1,380B vs trafilatura 994B). Raw counts exact, with the stage that removed them, adding up.
6. Linearisation: what extraction loses. Pool check on WARCs 0 to 2 (HTML kept whole): pages with indented <pre> code, <math>/TeX, tables; share kept with indentation/formula/row structure per extractor. Old page (M1 Pro, Oct 2026): trafilatura 1.11 kept 0 of 1,470 indented code lines with indentation, resiliparse 1,459; 0 of 804 TeX formulas for all but jusText. AICC (WebMainBench, team's own benchmark) in the aside.
7. Extraction ablation. Plan before the run (below). Result table (2 seeds each, C4 bits per byte, the four tests with chance), verdicts with pooled spreads, epochs beside each recipe. Literature: DCLM Table 3 (WET 20.7, trafilatura 24.5, resiliparse 24.1 CORE at 1B-1x), FineWeb 3.2 (figure only), 2602.19548 (ranking flips between 1B and 7B; its own noise caveat).
8. Cost. Time per page measured here on the same pages (one core), the pool's extraction hours for 200 WARCs; DCLM's 8x claim.
End: What extraction cannot fix: a page can be all main text and still bad (the next lesson's rule filters), not English, or a copy. Summary for later (heading exactly "Summary for later").

## At scale boxes (2 or 3 sentences, published number and who measured it)
- after 3: FineWeb ran trafilatura (favour precision) on every WARC page of 96 crawls (FineWeb paper, section 3.2; datatrove example).
- after 4: DCLM re-extracted its 240T-token pool with resiliparse, choosing it over trafilatura for speed at similar scores (DCLM Table 3).
- after 7: DCLM's 1B model gained 3.4 to 3.8 CORE points from re-extraction over WET.

## Run plan (written before any run)
- WARCs: S = the WARCs for which all three texts exist: WET (all 200), the world's trafilatura (pool/warc), our resiliparse (DCLM's settings, ~/kb_data/data/l3/pool_resi). WARCs 0 to 2 (kept whole by the world) plus the WARCs our watcher catches in the world's download folder before deletion (41 on). S fixed before tokens are written; listed in the result file. Added 2026-12-28 15:07, before S was fixed: a second resiliparse source, one download stream (scripts/fetch_resi.sh) re-fetching WARCs 3 on (deleted after extraction), so S also holds WARCs 3 to about 11.
- Stages after each extractor: the world's pipeline code unchanged: URL filter, extraction check (non-empty), language ID (English above 0.65), rule filters. No dedup (lessons 5, 6), no quality (7, 8). WET and trafilatura per-WARC outputs are the world's own (ids/first_wet/per_warc, ids/first/per_warc, the same code); resiliparse's run with the same run_per_warc.py, DC_WORLD pointed at a shadow folder whose pool/warc is our resiliparse text.
- Recipes: l3_wet, l3_traf, l3_resi = kept texts of stages 1 to 4 on S, in doc-id order; tokens with the world's tokens.write.
- Training: the world's train.py unchanged, 160M tokens (4,882 steps), seeds 0 and 1 (weights and data order), --evals 8; at most 6 runs; card 1, lock gpu1 (owner dc-l3), one run per hold, released between runs; never while dc-world waits.
- Measures: main: bits per byte on C4 (100 domains), probability of the right answer on HellaSwag, ARC-Easy, PIQA, SciQ (chance beside). Contrasts: Wikipedia, FineWeb-Edu bits per byte (biased, said so).
- Verdict: difference of means against 3 pooled spreads (sd pooled over the two recipes' seeds, each with its own); under that "cannot tell". Epochs per recipe stated beside the table (recipes smaller than 160M tokens repeat).
- Also reported: token yield per extractor, page overlap (Venn), FineWeb rows kept.

## Terms (where shown, named, defined)
DOM tree, element, tag, attribute (class, id), boilerplate (lesson 1, re-defined), main content, boilerplate removal, extractor, link density, trafilatura, resiliparse, readability (second opinion), XPath (in an aside only), fallback, linearisation, token yield, overlap, extraction ablation, recipe (lesson 2), bits per byte (lessons 1, 2), probability of the right answer, seed spread, pooled spread, cannot tell, epoch, URL filter, language ID, rule filters (named as later stages).

## Advanced
A1 extraction in depth (old ef-s0 hero, ef-s1 tree, ef-s2 four extractors with ef-casc, stg-jt, readability, WCEB; ef-s3 six extractors stg-x6; ef-s4 failures and the cache; ef-s5 tables, code and maths; ef-s8 defaults; ef-s12 cost), dated M1 Pro, Oct 2026; A2 for lesson 4 (ef-s6, ef-s7, ef-s9, ef-s10, ef-s13); A3 for lesson 10 (ef-s11). Root Pipeline lab's pip-s-extract and pip-s-source: copied into A1 (from the root's parts) or listed if they cannot be moved without the root's data. Tabs kept: Extraction comparer (mine), Rule workbench and Label browser (for lesson 4), unchanged.

## Amendment after review round 2 (2026-12-28)
Repetition control, added after review: recipe l3_traf_cut = pages of l3_traf chosen at random (numpy seed 3) until WET's
token count is reached (40,211 pages, 31,103,676 tokens against 31,103,517), written by src/lesson/make_cut.py, so a 160M-token
run reads it about 5.1 times like WET. Two sparrow runs, seeds 0 and 1, same settings as the other six. Comparisons: cut against
WET (text only) and trafilatura against cut (repetition and page choice), read with the same noise floor. Not planned first
because the recipes' sizes were known only after set S was fixed.
