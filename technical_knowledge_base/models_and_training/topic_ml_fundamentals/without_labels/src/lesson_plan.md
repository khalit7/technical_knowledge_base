# Lesson 6 (Without labels): the plan

Written before the HTML, 2026-12-22. Course plan: `../../src/course.md` (row 6); world: `../../src/world/README.md`. Numbers: the world's `numbers.json` or `out/numbers.json` from `compute.py`. Needs lesson 2 (held-out data) and Math lesson 1 (vectors, length); uses the probability of lesson 1 and the share right of lesson 3 in a clause.

## Opening
A shop has 6,000 old messages and nobody marked what they are about. What kinds come in? Which one is strange? If a new message arrives, which old one is it like? The page answers with one tool: distance.

## Sections: question / instance / idea / wrong idea / figure (minutes, main line)
1. **Distance and the nearest neighbour** (3): Maya against Lena, squared (6 - 5) and (3 - 3): 1. Five new messages: three right, Jonas wrong, Sofia a tie between Nadia (urgent) and Hugo (not). Wrong idea: the nearest is always alike. Figure: the plane with lines to the nearest.
2. **k nearest neighbours** (3): vote; k from 1 to 1,001 on the inbox, seeds 0 to 5: 0% / 17.8% up to always "not urgent". Lesson 2's curve, read from the other side. Figure: the two curves.
3. **Feature scaling** (4): hours written in minutes change every answer; share of the squared distance (account age 97.5%); scaling: minutes 18.9 to 17.5 (against the real time), urgent 0.865 to 0.855. Why both. One clue replaced ("new customer?"): 0.885. Wrong idea: scaling always helps. Figure: share bars. Real data: the wines (75.9% to 94.4%), Advanced A2.
4. **k-means** (5): by hand from Nadia and Tom: 40, 18.5, stop. From Lena and Hugo: 51, 17.87. Lena changes sides. Choosing k: 64.75, 17.87, 9.67, 4.67. Failures: long groups and unequal groups. Stepper + failure picture.
5. **Embeddings** (4): "i paid twice" is nearer to "i cannot log in" than to "you took the money two times" on word counts. Purity 0.44, chance 0.18, learned 1.00. Said clearly: the encoder had 2,000 pairs known to be about the same problem, a kind of label. Retrieval box.
6. **PCA** (3): 64.75 = 58.875 + 5.875; hours alone keep 90.9%, the best direction 91.1%. Picture: word counts 12.5%, learned 58%.
7. **t-SNE and UMAP** (3): three datasets whose truth we know: ten times wider drawn the same, five times farther drawn the same, noise with clumps. What stays: who is near whom (57% of the ten nearest, 13% on the flat view).
8. **Anomaly detection** (3.5): distance to the 5th nearest neighbour; random cuts by hand: 10, 12, 14, 15, 150. Spam found by both; the odd pair by neither, because each clue alone is ordinary enough and the measure adds clues up.
**How do you know it worked?** (1.5, not numbered): read samples, start again (59 of 100 pairs stay together, 13 by chance), mark a few.
**Build it** (2), **Summary** (2), **Part 2 closes** (1 + a closed problem), **Interview** (closed).

## Advanced
A1 nearest neighbours and the curse of dimensionality; A2 scaling on real wines; A3 clustering; A4 anomaly detection; A5 PCA, t-SNE, UMAP; A6 common mistakes; A7 how the numbers were made. A1 and A3 to A5 were A9 to A12 of the Trees page (written before this course); A2 was on the Normalisation page. Ids kept.

## Letters and words
k is the number of neighbours, then the number of groups: said when it changes. "Group" for a cluster, "centre" for a centroid. "Purity" defined by what it counts before its number. No other letter in the main line.

## Departures from the world's table
- `by_hand.new.nearest` names one message where two tie; the page names both.
- Its k-means start (Nadia, Tom) ends at 18.5, which is not the lowest sum (17.87); the page uses both starts to show that starts matter.
- Hours, marks and the message texts come from two generators; the texts are a sample of 800 with about 75 different wordings (said in the page).
