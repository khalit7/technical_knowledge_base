# Checker, lesson 7 (text_v6), against coldread_v6 EXPLAIN BACK

## Per section

**Opening.** Correct and complete. It leaves out only that neither page has a copy in the pool, which does not matter.

**1. Quality classifier.** Correct. Skipped: each example is labelled by its pile, with no person judging it; DCLM's negatives had already passed rule filters; the 0.636 and 0.00001 examples, with the 0.00001 floor; the at-scale result (30.2 against 27.5). The reader says outright that logit(x) is deferred, which is right.

**2. fastText.** Correct, with every step present. Added: "Nothing is stored per page except the final score" (the lesson does not say this). Skipped: no lowercasing and punctuation kept attached ("Why", "why?"); why the pushes sum exactly to the logit (a two-label softmax is a sigmoid, and there is no bias term); the strongest pushes ("–" at −479.8, "such as"); the end mark weighing more on short pages.

**3. Training one.** Correct. Skipped: why two halves are needed (a model remembers its training negatives); the evidence that one ranking is fair ("each half has 10.0% of its pages in the joint top 10%"); why ours differs from DCLM's (WET negatives against extracted ones, half the positives, no system turns).

**4. Positives.** One slip: "The two keep different kinds of site: the Wikipedia classifier keeps many more .gov and .edu pages, and DCLM's keeps more .io pages." The two classifiers just compared are ours (OH-2.5 + ELI5 and Wikipedia), but the site shares set Wikipedia against DCLM's. Skipped: the 12% overlap with DCLM's; the 6.3-point gap at 7B; the tempting wrong idea (Wikipedia is good text, yet it made weak positives).

**5. Keep rate.** Correct. Skipped: that only the order of the scores is used; the one reason the lesson gives for 9.0% against 22% (WET menu and footer words such as "About" and "©" push toward cc); the top 30% of pages holding 50.4% of tokens; and that recipes are matched by tokens.

**6. Classifier bias.** Mostly correct, with one wrong attribution: after "Ours punishes WET clutter...", it writes "It also splits "it's" ..., keeps .uk, .au and .nz pages at about half the rate of .com". The "it's" split is ours, but the half rate is DCLM's (5.8%); ours keeps .uk at 6.4%. Skipped: why the end mark pushes toward hq (our positives are shorter); the length pattern beyond the top band (short pages near 10.6%, middle lengths lowest at 6.1 to 7.6%); the Wikipedia classifier's biases ("References" for, "you" and "we" against); that spelling is a small part of the domain gap (13 pages); AskLLM's 82% agreement with its weak model.

**7. Random control.** Correct. Skipped: the caveat that a narrow pick suffering more from repeats is not ruled out (the reader states only "repetition alone does not explain"); "the four seeds do not overlap"; the 0.092 difference is given, but not the contrast sets' 7.2 and 3.4 spreads.

**8. Why did it lose.** Wrong: "Six explanations ... were each tested by changing one thing". The lesson says repetition has "No run" testing it alone, sparrow's size "Cannot be tested here", and the extracted-text test is pending. Skipped: Wikipedia's pick against DCLM's ("cannot tell", 2.0); explanation 2's numbers (OH-2.5 + ELI5 2.0, cannot tell; Wikipedia 10.7, worse; no floor); the evidence for 6 (DCLM-Baseline at 412M, and sparrow being 7 times smaller and 50 times shorter). The reader is right that the lesson names no cause.

**Summary.** Correct and complete for the six ideas. Skipped: the comparison table and "What is still open".

## Where the lesson itself is probably unclear

1. **Section 8.** It gives no best reading of the cause after "Next: what did cause it?" promises one. "DCLM's classifier may have seen some of these texts" refers to a pick that is not in the table. The floor and no-floor rules switch between tables. "4,538" reappears from section 4. And the reader's "each tested" slip suggests that "Each run changes one thing" reads as covering all six explanations.
2. **Section 6.** The end mark's reason sits on a bare "and". "Clutter words" has no exact list. The bands are merged. And the paragraph moves between DCLM's classifier and ours without naming each one, which is the source of the reader's .uk misattribution.
3. **Section 4, the site-share sentence.** "They keep different kinds of site" follows the comparison of our two classifiers, but its numbers set Wikipedia against DCLM's. That ambiguity is the source of the reader's slip.
4. **Section 5.** Why one cut keeps 22% of an extracted file against DCLM's own 10% is left unexplained, and only the WET gap gets a reason.
5. **Section 2.** "Repeating the same words earns nothing" reads as contradicting "such as" counting three times. It should say that repeating the whole page earns nothing.
6. **Section 3.** A rank correlation of 0.78 next to only 33% shared top picks is not reconciled: the bulk of near-zero scores drives the correlation.
