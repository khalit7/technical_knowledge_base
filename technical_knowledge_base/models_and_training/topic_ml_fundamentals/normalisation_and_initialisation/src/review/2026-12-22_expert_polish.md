# Lesson 8, expert check of the final polish
Tests: `expert_l8/r8.py`, `r8.log`. Counts of 32; new inboxes in brackets.

## (a) The chain holds in both networks
LayerNorm, hidden tables from 0.01, plain steps:

| | last table He | last table 0.01 |
|---|---|---|
| as is | 0 (0) | 0 (0) |
| hidden steps 100 times smaller | 31 (32) | 31 (32) |
| hidden steps 313 times smaller | 30 (32) | 29 (32) |
| one divisor per batch | 29 (32) | 30 (32) |

Same reason, milder: a 3% step is still about 17 times He's 0.2%. Its one pattern alone lowers difference over size at layer 20 from 0.17 to 0.0055; the step without it leaves 0.20. The loss builds up over the layers: 0.41, 0.13, 0.035, 0.006 at layers 5, 10, 15, 20. Section 5 names its network: no change. Section 8 (every table from 0.01, Adam): the 10% does not depend on the last table; 0 (0), one divisor 32 (32): no change.

## Errors
1. **Summary, LayerNorm row:** 60% holds only with the last table from He.
   OLD: "but a plain step is 60% of a weight of 0.01 and writes one pattern into all rows. Messages then differ only in size,"
   NEW: "but next to weights of 0.01 the steps are large, and they write nearly one pattern into all rows. Messages then differ almost only in size,"
2. **Interview, "does initialisation still matter?":** a 3% step does not overwrite.
   OLD: "Very small starting weights are overwritten in the first steps by a change that is almost one pattern. The examples then differ mainly in how much of it they take,"
   NEW: "Next to very small starting weights the first steps are large, and each is almost one pattern. Layer by layer the examples then differ more and more only in how much of it they take,"
3. **A7, "Which network is this?":** says that it fails, not why.
   OLD: "That is enough: 0 of 32 learn here too."
   NEW: "That is enough: 0 of 32 learn here too. The reason is the same, only milder: 3% is still 17 times He's 0.2%, and twenty layers add it up. With one divisor for all messages 31 learn."
4. **(e) The parent page still describes this page as teaching feature scaling**, `topic_ml_fundamentals/src/parts/30_tab_adv_c.html:110` and `39_tab_more.html:22`.
   OLD: "Feature scaling, initialisation schemes (Xavier,"
   NEW: "What feature scaling does to training, initialisation schemes (Xavier,"

(b) balance, (c) table and explanations, (d) sg-chf: no error.
