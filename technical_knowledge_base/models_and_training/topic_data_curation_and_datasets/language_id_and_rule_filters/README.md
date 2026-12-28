# Language ID and rule filters: what each rule drops, rightly and wrongly

Notion: none yet (a link page under Topic: data-curation-and-datasets is made when the lesson is published).

Lesson 4 of the course on data curation and datasets (built 2026-12-28). Reading: language identification with fastText's lid.176 (character pieces, one average, 176 probabilities) and FineWeb's 0.65 threshold with its wrong drops (short text, code, maths, mixed pages); the rule filter as a statistic, a threshold and a verdict; Gopher's repetition and quality rules, C4's line rules (and the terminal-punctuation rule FineWeb left out), FineWeb's three rules and how they were found from histograms, each on real pages it drops rightly and wrongly with the share of pages and tokens it removes; where the papers' numbers differ from the code; and a rule-family ablation on sparrow at 160M tokens. Advanced: every family alone, every run and measure, the URL filter, disputed points, the labeller, library defaults, and the older pages' language-ID and rule units. Tabs: Rule workbench, Label browser and Pipeline lab, from the older pages.

Interactive page: `index.html`, built from `src/` (`bash src/build.sh`; see `src/README.md`).
