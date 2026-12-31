# Lesson 7, fix list 5 (reports: coldread_v5.md, expert_v5.md). Expert: no error. Newcomer: sections 6 and 8 at 3. Round 6 is the last review round.

## A GPU job after 08:00 on 2026-12-31 (not before): explanation 2 gets its missing control
Score the 10% random control checkpoints (both seeds) on the held-out OH-2.5 + ELI5-style set (an evaluation only, a few minutes on card 1 under gpu1, owner dc-l7, released after). Then explanation 2 compares each top-10% pick against its random control on text like the positives: that is the test this explanation predicts a gain on. Write the block from the result (NOISE FLOOR: this set has no FineWeb floor, so use the pooled spread of the control's two seeds and the picks' seeds, and say so). Until then, do all the text fixes below.

## Section 6: rebuild the length paragraph around the measured pattern (the newcomer's change, corrected by the expert)
- One opening sentence with the pattern exactly as measured: our classifier keeps long pages most (28.4% over 3,200 tokens, 13.1% from 1,600 to 3,200), middle lengths least (6 to 8% from 200 to 1,600), and very short pages near the 10% average (10.6% under 200). A small table or chart of the bands.
- Then two labelled mechanisms: (a) clutter words occur 1 to 2 times per page whatever its length, so their pull, divided by N, fades on long pages (12.0 to 0.46 per 1,000 words): "consistent with" the long pages' high keep rate, not proven; (b) the end mark's push (+964, once per page) divided by N lifts short pages, which may be why they are not the lowest.
- Section 2: replace "length earns nothing by itself" with "repeating the same words earns nothing; but anything that appears once per page, like the end mark, weighs more on short pages (section 6)". Say in section 2 why fastText adds the end mark </s> (one clause).
- Summary: drop "very short texts"; "keeps British domains at half the rate" -> DCLM's classifier only (ours: 6.4% and 7.5%).
- The aside's "Core about 28.5, against over 31": say which table and model size, so it does not clash with section 1's 30.2.

## Section 8
- "(C4 1.446 and 1.431)": label it "(the random control's two seeds: C4 1.446 and 1.431, mean 1.439 as in section 7)".
- Explanation 2: open with what it predicts ("if the evaluation text were the cause, the picks would do better than random on text like their positives"), then the result (the GPU job above).
- Sparrow's size: sections 7 and 8 compare with two different DCLM runs (1B: 23x and 180x; 412M: 7x and 50x): name each run where its ratio appears.

## Smaller
Section 1: "fastText (section 2) adds 0.00001 to each probability it prints, so 0.636 is shifted too, by a negligible amount" (check). Section 2: "exact" -> say what is exact (the pushes add up to the logit, step 5); introduce the softmax output in one clause before using it. Section 3: define "system turns" in a clause; "about 5% (section 4 derives it)". Section 5: the 22% against 9.0% argument: say plainly what differs (extracted text keeps more pages than WET; DCLM's 10% is of its own extracted pool) without overclaiming. Olmo 3 aside: how pages get a topic (WebOrganizer's classifier). Opening figure: "6 lines" -> what is shown. Expert: s7_length.py path -> ~/kb_data/data/l7/out.

## After
Rebuild, checks in ONE browser hold, main line at most 25.5 min, reports masked to src/review/, Review round 5 in src/README.md. CPU only until 08:00; then the one GPU job; then rebuild and report in under 250 words.
