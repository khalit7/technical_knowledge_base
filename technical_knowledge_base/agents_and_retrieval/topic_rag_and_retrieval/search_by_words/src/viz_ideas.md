# Visuals: Search by words

## Built
| Figure | Section | Kind | Why |
|---|---|---|---|
| the four steps on one passage | 2 | static | what each step changes and drops, on real words |
| claim and passage with shared words marked | 2 | static | the match, seen in the text |
| the index filling up | 3 | animation, 7 steps | the change is the point; the whole index of 77 words fits |
| one claim answered from the lists | 4 | animation, 9 steps | running sums grow entry by entry |
| idf curve | 5 | static | the shape, with the claim's five words on it |
| saturation curve | 6 | static | the flattening against "every mention in full" |
| two passages as strips of tokens | 7 | static | same three hits, different length |
| the BM25 loop | 8 | animation, 12 steps | the same figure as section 4, so only the added value is new |
| k1 and b sliders | knobs | widget | answers a question asked in the text: can a setting bring newborn into the first three? |
| first five abstracts | 9 | static | a real ranking |
| ranking and the two passages | 10 | static | the wrong one found, the right one absent |
| k1 and b grid | A1 | static, two sets | training against test claims |

## Rejected
- A 3D view of the index: words by passages is a flat table, depth adds nothing.
- A bar chart of the ladder in section 9: five numbers and their ranges read better as a table.
- A live search box over the tiny library: with eight sentences most typed claims find nothing.
