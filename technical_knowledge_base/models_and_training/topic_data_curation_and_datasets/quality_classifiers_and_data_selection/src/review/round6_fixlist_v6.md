# Lesson 7, fix list 6 (round 6, the last: coldread_v6, checker_v6, expert_v6). CPU only; no GPU job is needed.

## Section 8 (FOLLOW 3): the main fix
1. Explanation 2, the expert's error: score the Wikipedia pick on text like ITS positives: lesson 2's Wikipedia set, from runs that already exist (pick 1.5901, 1.5772; control 1.5793, 1.5790: +0.0045, 0.3 spreads at the 0.0139 floor: cannot tell). Keep the OH-2.5 + ELI5 pick on the OH-2.5 + ELI5 held-out set. Verdict "not supported" stays, now because neither pick beats random pages on its own kind of text. Say DCLM's own pick was never scored on this set (why, in a clause), and our pick with the same positives stands in for it. Cut "DCLM's classifier may have seen some of these texts" unless you can give its reason in one clause.
2. ONE spread rule in every table of section 8: the NOISE FLOOR rule (max of pooled spread and the measure's floor; for the held-out OH-2.5 + ELI5 bpb use the FineWeb-Edu bpb floor 0.0102 and say so: Wikipedia-pick row then 9.5 spreads if you keep it anywhere). Where a figure has one seed, say "one seed: no verdict" instead of a spread.
3. Six verdicts in one wording: "supported", "not supported", "cannot tell", "not tested here (why)". Drop "each run changes one thing" where it reads as covering all six; say which three were tested by a run, and which were not (repetition alone, sparrow's size, extraction pending).
4. End section 8 with "Our best reading", a short plain paragraph answering section 7's "what did cause it?" as far as the runs allow, written ONLY from the numbers on the page: what is ruled out, what is left, what would settle it. Mark it as a reading, not a result.
5. The two 4,538s: one clause saying the held-out set's size equals the section 4 overlap by coincidence (both true), or show the held-out set's count where it is defined.

## Other sections
6. Section 6 (FOLLOW 3): name the classifier in every sentence (DCLM's or ours); list the clutter words exactly (or link the list in an aside) before the count is used; say in one clause why </s> is the strongest positive feature (one per text, weighted 1/N, so it weighs more in short texts); keep the length table to what the text uses.
7. Recaps: section 5's recap and anywhere else: "DCLM's classifier keeps British domains at half the rate" (ours: .uk 6.4% and 7.5%).
8. Section 4: "They keep different kinds of site": say these shares set the Wikipedia classifier against DCLM's.
9. Section 5: one clause on why the same cut keeps 22% of our extracted pages against DCLM's 10% (its 10% was of its own pool; give the reason you can support, or say it is not known).
10. Section 2: "repeating the same words earns nothing" -> exact: the score is a mean over a page's words, so a page made of one sentence repeated scores like that sentence once; repeated words inside a page still each push.
11. Section 3: "system turns" defined at first use; one clause on how rank correlation 0.78 fits with only 33% of the top picks shared.
12. Section 1: mark the "At scale" box closed, or define PageRank, embedding classifier, AskLLM and perplexity filters in a clause each where they appear.

## After
Rebuild; term order, ledger, checkpage fail=0, check_times, privacy grep; header "plus M in closed asides". Write text_v7.txt with html_utils/lesson_text.py into review_work/l7/. Report in under 200 words with section 8's six verdicts and the best-reading paragraph's text.
