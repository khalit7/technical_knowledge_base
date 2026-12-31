# Lesson 7 expert review, v2 (2026-12-28)

**One small error remains; everything else from round 1 is fixed.**

## Error
- **Section 8, Repetition**: "Lesson 3 saw repetition matter: about two thirds of its C4 gain came from a difference in repetition (2.9 against 5.1 epochs)." Lesson 3 gives this as point estimates (63% and 37%) and says "the split is not settled", because its cut recipe has a wide seed spread. Add "in point estimates, not settled".

## Round-1 points, checked
- **Floor**: make_data.py `cmp()` now uses `max(pooled, FLOOR)`, and FLOOR is asserted against fineweb_s0..s2. My recompute gives the same numbers:
  - Section 7: C4 8.0, HellaSwag 2.8 (cannot tell), ARC-Easy 3.6, Wikipedia 7.2, FineWeb-Edu 3.4.
  - Section 8: Wikipedia pick 6.1, OH-2.5 + ELI5 pick 3.2, the held-out set 1.0, the 30% pair 2.0 floor spreads, the random control against all pages 0.0.
- **Wikipedia pick against DCLM's: 2.0 is right.** The gap is 0.022236 / 0.0114 = 1.951, which rounds to 2.0; my 1.9 was truncated. The verdict, cannot tell, is unchanged.
- **0.54 epochs**: fixed in the text and the caption.
- **"All seven stages"**: gone; "Where we are" now says WET needs no extraction.
- **Positives and negatives**: now named consistently; "reference set" keeps lesson 2's meaning. Each classifier has 100,000 of each (half of DCLM's) in sections 3 and 4 and the So far box. The ranking across the two halves is explained.
- **How our positives differ from DCLM's**: stated. One wording note: "the system turns behind DCLM's top features" is an inference, though a likely one: OH-2.5 has 386,175 system turns, and "You are an AI assistant" appears 296,389 times. "Probably behind" would be exact.
- **Section 8**: in the agreed order. The held-out-set caveats (little power, DCLM may have seen the texts) are in, and so are the cut and epoch confound and the interaction clause.
- **Licences**: "neither card states a licence".
- **A4**: now 54.1 with rules everywhere, 55.5 with no rules, the FineWeb-Edu classifier for the 18.1%: correct.
- **Further reading**: current titles. The times match the headers of lessons 1, 3, 4, 5, 6 and Data mixing. Note: Synthetic data is being rebuilt by another session (title "Synthetic pretraining data: rephrasing and textbook-style text", time PENDING), so the "42 min, plus 13" quote and the link text will go stale; leave it for check_stale.
- **Doubtful points**:
  - Length and the end mark: reconciled.
  - Cashback page: 0.0000003 is right (σ(-14.89) = 3.4e-7).
  - Years: rewritten; ours does punish 2024 and 2023.
  - British domains: now called a disparity. The new "raised the logit by 0.065 on average, moved 13 into the keep set" matches src/data/out/dialect.json (mean_delta 0.0650, drop_to_keep 13; 1 page left the keep set, net +12).
  - R²: now limited to the two tasks.
  - Summary table: the column is relabelled as an overlap.

## New in v2, also correct
- **Section 5**: "About" -341 and "©" -273 (vocab_dclm.json: -340.9, -273.0).
- **Core scale and Table 4 methods**: correct (DCLM).
- **SciQ**: "near 0.58, not near chance" is right (0.572 and 0.591).
- **Summary**: 8.0, 3.6, 6.1 and 3.2, with "seems to lose less (one seed)".

I found nothing else wrong in the Reading text.
