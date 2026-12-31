# Lesson 7, fix list 1 (reports: coldread_v1.md, expert_v1.md; read both whole first; the expert's scripts: ../expert_l7/)
Newcomer: sections 4 and 8 at 3, the rest 4 to 5. Expert: 9 errors, the first decisive.

## 1. The NOISE FLOOR (expert error 1): apply it everywhere
cmp() in src/lesson/make_data.py must use spread = max(pooled spread, FineWeb's 3-seed sd per measure) exactly as common_lesson.txt and lessons 2 to 6 do (assert the floors against fineweb_s0..s2). Recompute every verdict, the Summary, the So far boxes and the pooled-spread definition. Expected (expert): section 7 C4 8.0, HellaSwag 2.8 cannot tell, ARC-Easy 3.6, Wikipedia 7.2, FineWeb-Edu 3.4; section 8 Wikipedia pick against random 6.1, Wikipedia pick against DCLM's 1.9 cannot tell, OH-2.5 + ELI5 pick 3.2. Rewrite every sentence that depended on the old numbers.

## 2. One meaning per word (newcomer's main point)
"Reference set" keeps lesson 2's meaning only (the evaluation text sparrow's bits per byte is measured on). The classifier's training examples are "positives" (and "negatives"); name them once: "DCLM calls its positives reference data; we say positives, because lesson 2 already uses reference set for evaluation text". Rename section 4 (e.g. "Choosing the positives"). Section 8's held-out OH-2.5 + ELI5 text is "an evaluation set made of the same kind of text as DCLM's positives".

## 3. Section 8: final order
(a) The result to explain: DCLM's top 10% loses to its random control (C4 8.0 spreads at the floor).
(b) Test 1, the positives: our Wikipedia pick also loses (6.1), our OH-2.5 + ELI5 pick also loses (3.2, its seeds far apart); Wikipedia pick against DCLM's: cannot tell (1.9). So the choice of positives does not rescue it here.
(c) Test 2, the evaluation text: on held-out OH-2.5 + ELI5-style text the picks cannot be told apart (1.0); say that this test has little power (the pick's two seeds differ by 0.062) and that DCLM's classifier may have seen some of these texts (it sampled 100K OH-2.5 rows plus ELI5 posts), ours did not.
(d) Test 3, the cut: one seed each, a direction only: top 30% is 0.022 bits per byte worse than random 30%, top 10% 0.092; the 30% pair also differs in epochs (1.08 against 2.985): say so; "a looser cut seems to lose less", not "the stricter the cut, the bigger the loss".
(e) Repetition: the random control equals all pages read at the same budget (0.54 epochs: fix "read once"); an interaction (a narrow pick suffering more from repeats) is not ruled out: one clause. Square it with lesson 3 (about two thirds of that lesson's C4 gain came from repeating less at 5.1 against 2.9 epochs) in one sentence.
(f) What remains open: the extracted-text pair (pending) in one sentence, with "the course's running pipeline (the world)" named.

## 4. Other expert errors
- 3: 100,000 positives and 100,000 negatives per classifier, 200,000 in total over two halves; make section 3's list, its So far box and section 4 agree; say how the two halves' scores make one ranking (each page scored by the classifier that did not train on it).
- 4: our positives differ from DCLM's too: half the size, OH-2.5 without its system turns (DCLM's top features "assistant.", "You are", "an AI" come from them), ELI5 without top-answer selection; A2 lists the system-turn difference.
- 5: "All seven stages": on WET text the extraction stage is skipped; fix "Where we are".
- 7: A4: MMLU 54.1 with rules everywhere (55.5 is no rules at all), as lesson 4 says; 18.1% is of tokens rated high by the FineWeb-Edu classifier.
- 8: licences: "neither card states a licence" (no "published for research").
- 9: Further reading: current titles (lesson 3 "Extraction: from a page's HTML to its main text", lesson 5 "Exact deduplication: hashes of documents and lines", lesson 6 "Near duplicates: MinHash and LSH", lesson 4 "Language ID and rule filters: what each rule drops, rightly and wrongly"), linked by id; drop "section 9", "paired documents"; current reading times.

## 5. Doubtful points and newcomer points
- Section 2: say once that with two labels fastText's softmax equals a sigmoid of the difference of the two output rows times the averaged word vector, that the rows are learned, and that there is no bias term (which is why the pushes add up exactly). Reconcile "length does not count by itself" with section 6's division by N and with the long kept pages (median 1,500 against 839 tokens): one sentence.
- Section 5: drop "the old version of this page" or name it once; explain 22% against DCLM's 10% (DCLM's 10% is of its own extracted pool; ours is of a different pool; give the reason you can show).
- Section 6: give the size of the British-domain raise, and call it a disparity, not a cause; the "years" explanation: ELI5 posts are not from 2023, and our classifier punishes 2022 to 2024: rewrite or drop. "cleaner text scores higher" is a disparity. "R² below 0.3": DCLM gives it for two tasks only. The cashback page's 0.00001 is fastText's floor; its probability is 3e-7.
- Section 7: "All four accuracies sit close to chance" is false for SciQ (0.572 and 0.591 against 0.25): say which are near chance.
- Summary table: the column is an overlap over the union of the two top-10%s, not a share of DCLM's top 10%: relabel or compute shares.
- Section 1 At scale: name the seven methods or drop "seven"; give Core score a scale in a clause.

## After
Rebuild, all checks in ONE browser hold, main line at most 25 min (it was 26: section 8's order should not add length; cut elsewhere), reports copied masked to src/review/, Review round 1 in src/README.md. Report in under 300 words.
