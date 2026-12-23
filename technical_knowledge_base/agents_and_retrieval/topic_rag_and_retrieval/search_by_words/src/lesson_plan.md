# Lesson plan: Search by words: the inverted index and BM25 (lesson 1)

**Question**: how do you find the right passage among 5,183 without reading them all?
**Slogan**: It finds the words, not the meaning.
**Prerequisites**: lesson 0 (wren, passages in front of a model), restated in a clause. Not assumed: token, index, logarithm weights, any search term.

| Section | One idea | Numbers (`runs/out.json`, the tiny world) |
|---|---|---|
| 1 Reading everything | the same work for each claim, nearly all of it for nothing | 1,167,322 words, 0.17 s; "prison" in 7 of 5,183 |
| 2 Search tokens | texts meet only on identical tokens; each step loses something | jail 16 words, 14 tokens; Bcl2 place 72, BCL-2 place 2 |
| 3 The inverted index | turn passage to words into word to passages, once | 77 words, 92 entries, 96 tokens, average 12 |
| 4 Answering from the index | read the claim's lists, add to running sums, sort | 11 entries; jail 7, needs 2; 4,715 entries against 1.2 million words |
| 5 Idf | a rare word says more | 21 abstracts tied at 3; 11.507 against 8.223 |
| 6 Saturation, k1 | repeats count less and less | needs 7.686 to 3.744; 154, 130, 163 of 188 |
| 7 Length, b | the same hit counts more in a short passage | 3.170 tie; 3.384 and 3.221 |
| 8 BM25 | the three repairs in one sum | jail 11.168 by hand; the loop on birth weight, newborn fifth with 1.919 |
| knobs | they rescale found words, they cannot find missing ones | newborn never in the first three |
| 9 Full library | what each repair is worth | 137, 154, 130, 163, 167 of 188 |
| 10 Vocabulary mismatch | other words missed, same words found | twins has no token in common; 72% against 31% of the claim's words |

**Order of the failures**: count (Polymeal tie), idf (needs), k1 (placenta and menopause tie), b, then the failure that no setting repairs. Each repair answers the failure before it.
**Asides**: why the logarithm, the 1 and the 0.5; why no setting helps; terms.
**Not here**: ranking metrics (lesson 2), embeddings (3), hybrid search (7), storage of postings (Databases, "Search and vector databases").
