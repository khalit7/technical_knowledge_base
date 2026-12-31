# Lesson 10 plan: Personal data, toxicity, licences and opt-outs

Written 2026-12-28 before the runs and before any HTML (dc-l10). Numbers marked [run] come from the scripts in
`src/data/` (copies of `~/kb_data/data/l10/scripts/`), filled in after they ran.

## The question
A page can be clean, unique, good and not a test item, and still not belong in training data: it names a person, it is
abusive, its owner said no, or its licence forbids it. What do pipelines remove for these reasons, how, and at what cost?

Lessons 3 to 9 asked whether a page teaches sparrow something. This lesson's four reasons are not about that at all:
they are about the people the text belongs to or talks about. So the course's oldest question changes shape: for most of
these steps a small model cannot show a score change (the share removed is tiny, or the harm is not something bits per
byte measures), so the lesson measures **what was removed or changed**; only the opt-out step removes enough to train on,
and it gets the sparrow runs.

## Recipe used
All counts on **the first pipeline without quality, on WET text** (world recipe `first_wet`: stages 1 and 3 to 6, 208,398
pages, 294,037,036 sparrow tokens). It is the recipe lessons 2 and 9 train on; the trafilatura rows are not finished
(common brief). Said once in the opening, and in each sources line.

## Core ideas (section headings, "Name: the plain question")
1. **PII scrubbing**: what does a regular expression find, and what does it leave? (personal data)
2. **Toxicity filtering**: a classifier on every sentence, and where to put its threshold.
3. **robots.txt opt-outs**: how a site says "not for AI crawlers", and when that is read.
4. **Data compliance gap**: what does honouring the opt-outs cost sparrow?
5. **Licence layers**: who owns a crawled page, and what the courts said (dated table).
6. **Provenance**: tags kept beside the data make a removal a join.

Six core ideas (brief allows up to 8).

## Opening
- Where we are: lesson 9 removed the pages that hold the test's own questions. Lessons 3 to 8 judged pages by whether they
  teach sparrow; lesson 9 by whether they leak the test.
- The problem: four real pages of first_wet that pass every stage so far, each with a reason not to train on it (figure:
  four cards): a page with a person's e-mail and phone (masked), a page with a sentence Dolma's classifier scores as hate
  (shown as its score and a neutral description, no text), a page whose own site's robots.txt in July 2024 said
  `User-agent: GPTBot Disallow: /`, a page that ends "All rights reserved".
- At the end you can: run a PII scrubber and read its counts, set a toxicity threshold knowing what it removes, label pages
  by their site's opt-out and measure the cost at fixed compute, read a licence by layers, and keep the records that turn a
  removal request into a join.
- You need: lessons 2 (verdicts at fixed compute) and 7 (a fastText classifier, re-defined here in a clause).

## Section 1. PII scrubbing
- Def box: PII scrubbing: find strings that identify a person (e-mail addresses, IP addresses, phone numbers) with fixed
  patterns, and replace them (mask) or drop the page.
- Worked instance: FineWeb's own code (datatrove `PIIFormatter`, the two regexes) run on first_wet. Show one real page
  before and after (masked: the before view shows the address with its letters hidden). The algorithm as numbered steps
  (find e-mails, replace in turn with two example addresses; find IPv4, keep only `is_global`, replace with one of six;
  nothing else). Printed code = the script that ran.
- Counts [run]: pages edited, e-mails, public IPs; the rough sort (role addresses, Cloudflare's "Your IP" = the crawler's
  own address, version numbers).
- Dolma's rule: three regexes (e-mail, US-style phone, IP), 1 to 5 spans masked with special tokens, 6 or more: page
  removed. [run] counts on first_wet against Dolma's reported 0.02% and 0.001% (WET text keeps contact footers: say so).
- Why FineWeb left phones out: card quote; our phone matches are mostly business numbers labelled "Tel" (rough sort).
- What it misses: names with context (an after view where the name next to the scrubbed address remains).
- Wrong idea: "PII scrubbing removes personal data". It edits two shapes of string.
- Check: predict what `PIIFormatter` does to "version 4.2.1.7" (old page's predict, moved here).
- At scale: Dolma 0.02% masked, 0.001% removed; masking vs removal no measurable difference (Dolma's ablation).
- Aside "Why not a name detector?": Presidio, cost, false alarms; points to Advanced A1 (old detector view).

## Section 2. Toxicity filtering
- Def box: a classifier scores each sentence for hate or sexual content; sentences above a threshold tau are removed.
- Worked instance: Dolma's two fastText classifiers (Jigsaw), per sentence (blingfire), on first_wet [run]: histogram of
  sentence scores (piled at the two ends), the two thresholds marked; characters and sentences removed at each; pages
  touched.
- Dolma's naming trap: "High Threshold" tau = 0.4 removes LESS (5.5 to 7.3%), "Low Threshold" tau = 0.0004 removes more
  (29.1 to 34.9%). The strict one scored better downstream; Dolma shipped the lenient one to keep enough tokens.
  (The brief's wording "Dolma's permissive choice did better" is inverted; paper section 5.3 read 2026-12-28.)
- What the strict threshold removes on our pages: harmless sentences above 0.0004 (read by hand, short harmless excerpts).
- The trade-off: Longpre (toxicity filters lower toxic generation and cost task scores), Li et al. (more toxic data, easier
  to detoxify). No sparrow run: [decision] the lenient cut touches too little to measure, and bits per byte cannot measure
  toxic generation; stated in the main line.
- Wrong idea: "more filtering is always safer and free".
- Check: which of Dolma's two thresholds removes more?

## Section 3. robots.txt opt-outs
- Def box: robots.txt: a file at a site's root, groups of rules per crawler name (user-agent token); RFC 9309; read by a
  crawler before it fetches.
- Worked instance: a real robots.txt of a pool host from Common Crawl's own capture (July 2024), with GPTBot disallowed;
  matching rules, longest match wins (protego).
- It acts at fetch time: CCBot obeyed the CCBot and * rules in July 2024, so the pool holds only pages CCBot was allowed;
  the AI tokens (GPTBot, ClaudeBot, Google-Extended ...) are other companies' crawlers, which Common Crawl does not obey.
  So a page can be in the crawl while its owner told AI crawlers no.
- Measurement [run]: Common Crawl's own robots.txt captures of CC-MAIN-2024-30, found with its columnar index (subset
  robotstxt), one capture per host; Fan et al.'s 13 AI tokens plus *; share of first_wet pages and tokens whose URL is
  disallowed for at least one; per token. Classes that add up: 200 parsed, via redirect, 4xx, 5xx, none.
- Not live robots.txt: July 2024, said so. Today's files would show more (Longpre: restrictions grew; old page's bars).
- Signals beyond robots.txt (aipref still a draft) in a closed aside.
- Wrong idea: "robots.txt removes my pages from existing datasets."

## Section 4. Data compliance gap
- Def box: the score difference between a model trained on all the data and one trained only on data whose owners did not
  opt out, at the same compute (Fan et al.'s name).
- Predict then reveal: Fan et al. 1.5B, 100B tokens: 42.5 vs 42.8 average; FineWeb-Edu lost 8% of tokens (Jan 2025 files).
- sparrow [run]: first_wet (runs first_wet_s0, s1, existing) against first_wet minus disallowed pages (new recipe, seeds 0
  and 1), 160M tokens each, both under one epoch. Main measure: C4 bits per byte and four accuracies with chance, verdict per
  measure with spread = max(pooled spread, FineWeb reference spread); "cannot tell" under 3.
- Plan written before the run: compared = first_wet vs first_wet_compliant; seeds 0, 1; measures = main measure; prediction
  = cannot tell on all five.
- What it does not show: domain gaps (Fan: biomedical, news), memorisation (LCCS).
- At scale: Fan et al. numbers; Longpre Consent in Crisis.

## Section 5. Licence layers
- Def box: a crawled page carries four layers of rights: the content's copyright, the crawler's terms, the dataset's
  licence (the compilation), the access gate; a field on a higher layer cannot remove a duty below.
- Worked instance: the "All rights reserved" page; FineWeb's ODC-By covers only the compilation.
- Dated table (not legal advice; each row: date of decision, what was decided, read on): Bartz, Kadrey, Thomson Reuters v.
  Ross (3rd Cir. 2026-09-29), In re OpenAI / NYT pending, GEMA, Getty Court of Appeal 2026-12-10, EU AI Act Art. 53.
- Wrong idea: "courts have decided training is fair use".

## Section 6. Provenance
- Def box: provenance: for each document, where it came from and every decision taken on it, kept as columns beside the
  text (Dolma's attribute files); then a removal is a join.
- Worked instance on our world: the world's `ids/<recipe>/<stage>.removed.parquet` and this lesson's tags (pii, tox, robots)
  are attribute files keyed by doc id. Torstar's notice to FineWeb (22 Jan 2025, v1.3.0): 353 domains [run]: 23 pool pages,
  2 in first_wet, 0 FineWeb v1.4.0 rows; found by one join in seconds.
- Wrong idea: "a takedown means re-running the pipeline".

## Close
"You can now ...", checklist, Summary for later (six ideas, a table of the four reasons: what is removed, how, share on
first_wet, cost), new terms, what is still open: next lesson 11, mixing sources (plain text title, not built yet).

## Advanced (old material, labelled with its source and date)
A1 personal data (old dg-s7 with the PII detector view, eight corpora, per-type counts, Dolma's URL-regex bug, Pipeline lab
PII view pip-s-pii); A2 toxicity (old ef-s11 with its figure); A3 opt-out mechanics (old dg-s8: tokens table, RFC rules,
signals, EU template, Kneschke; pc-rb robots bars across crawls); A4 licences (old pc-s7 layers widget and courts as of
2026-10-14 superseded by section 5's table; Tool map licences tm-s-lic; terms of use sy-s8); A5 provenance (old dg-s9
stepper, documentation formats, Data Provenance Initiative, run0 datasheet); A6 this lesson's measurement details.

## Terms and symbols (where shown, named, defined)
PII (s1 def box), personal data (s1), regular expression / regex (s1, clause), mask (s1), public (global) IP address (s1),
role address (s1), span (s1), special token (s1), quasi-identifier (s1 aside), toxicity (s2), classifier (s2, clause,
lesson 7), fastText (s2 clause), Jigsaw (s2), sentence splitter (s2), threshold tau (s2), robots.txt (s3), user-agent token
(s3), crawler (s3), CCBot (s3), Disallow / Allow rule (s3), longest match (s3), capture (s3, lesson 1), host (s3),
opt-out (s3), data compliance gap (s4), compliant recipe (s4), pooled spread, cannot tell (s4, lesson 2), copyright (s5),
licence (s5), compilation (s5), fair use (s5), provenance (s6), attribute file (s6), join (s6), takedown (s6).
