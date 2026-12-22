# Expert check of the final polish, lesson 12

## ERRORS
1. **Section 7, Dapper: "(An average counts the slowest requests too; our p50 does not.)"** True, but it does not explain why sampling removed Dapper's cost and not ours. In `l12_cost.json` tracing added 0.41, 0.41 and 0.29 ms to our average, and 1 in 10 still added 0.29, 0.15 and 0.15, about half. Dapper's section 4.1 gives a better reason: annotating an unsampled span costs about 9 ns. Write: "(A dropped trace cost Dapper almost nothing; our wrappers still run.)"

2. **Section 8, aside on the longer query: "The second rule does not help, because the app answers its scrapes."** This sentence is unchanged, but the second rule is now printed only later, so the reader has not met it. Write: "The rule for a silent app, further down, does not help either, because the app answers its scrapes."

## DOUBTFUL
- **"(Here it starts over after all 1,000 users, until we stop it.)"** True of the run, but the job charges cards, so it sounds as if everybody pays again each minute. Better: "(Our test has only 1,000 users, so the job starts over until we stop it; a real one would have more users.)"
- **"Run again soon, ... nobody pays twice"** reads as if "nobody" were run again. Better: "If it is run again soon, before the provider forgets its keys, nobody pays twice or gets credits twice."

## CHECKED
- **Key.** User and month is right for a monthly renewal: a rerun makes it again, and next month's differs. My crash walk gives one payment and one credit at every point.
- **Summary.** The stopped job sent no keys (`l12_topup.py`), so asking the provider first is right.
- **Job.** It loops over 1,000 users; 19 batches in the fault, so it did start over.
- **Section 7.** p50 0.81 to 0.78, p99 4.54 to 3.44 ms, lower in every repeat. The p99s of the first two rows overlap between repeats, so "means nothing" is fair.
- **Section 8.** `labels` and `job` are right; both rules match `rules.yml`.
- **The 174** (second 168.81) falls in the full-pool spell (167.69 to 168.82), so the pointer is right.
- **Rest.** 30 s in the figure; a few dozen (52) series; conversation 129; the cast list; printed code matches its source; no em-dashes.

Fix first
