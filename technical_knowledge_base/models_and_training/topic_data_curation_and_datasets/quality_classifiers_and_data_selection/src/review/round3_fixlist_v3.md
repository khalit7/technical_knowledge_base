# Lesson 7, fix list 3 (reports: coldread_v3.md, expert_v3.md; read both first)
Newcomer: section 8 at 3, the rest 4 to 5. Expert: 1 error.

## Section 8: open with the list (the newcomer's single change)
Right after the one-sentence result, a numbered list of the six explanations, one line each: what it claims, and which table row tests it (or "no row tests it here"). Then the table, then one short paragraph per explanation, then the closing verdict list. Every reference by number points back to this list; nothing is called "explanation 3" before the list.
- "(4,538 held-out ... texts; the same count as section 4's overlap by chance)" reads as "the overlap expected by chance": write "(4,538 held-out texts; that it equals section 4's overlap count is a coincidence)", or drop the remark.
- Expert error, explanation 6: use the expert's sentence: "DCLM measured the filter's gain over the same pool unfiltered at 1B (Table 4: 30.2 against 27.5), and DCLM-Baseline beats RefinedWeb even at 412M weights (Table 33). Nobody has measured it at sparrow's size, 7 times smaller and 50 times shorter, and this course cannot train larger." Check "7 times" and "50 times" against sparrow's 60M weights and 160M tokens before keeping them.
- Verdict 2: "no control measured at 10%" instead of "untested at the 10% cut".
- "Narrow pick" (section 7 and here): define it in a clause (a pick whose pages are alike, so repeats add less new) or say it plainly.

## Smaller
- Section 2: put the formula first (push of a word = its row times (hq row minus cc row)), then the two reasons it is exact (two-label softmax = sigmoid of the difference; no bias). The figure's colour rule after push is defined.
- Section 3: the 33% overlap: give the chance baseline here (about 5%, shown in section 4) in a clause.
- Section 4 aside: "6.3 points apart": give Core's spread or the scale so the gap can be judged.
- Section 5: name the 15-trillion-token crawl (which dataset).
- Section 6: name the other causes you can show (or say "causes we did not separate"); move the .gov rates to their own sentence that says why they are there; one clause squaring "the score is a mean and the end mark favours short pages" with section 5's long kept pages.
- Opening: "the other stages leave 208,398 pages": add "(WET text skips extraction)".
- Summary: "folds" is taught only in a closed aside: either define it in the main line or drop it from the summary's terms.
- Header: "plus 5 in closed boxes" -> "plus 5 in closed asides" (check_times reads only "asides").

## After
Rebuild, all checks in ONE browser hold (browser lock), main line at most 25 min, reports masked to src/review/, Review round 3 in src/README.md. No GPU. Report in under 250 words.
