# Lesson 17 of the retrieval course: plan (2026-12-24, before the page)

**Question.** Some questions have no passage that answers them ("On which questions do these studies disagree?"), and some have an answer that is a chain through several texts. Does it help to turn the texts into a graph first?

**The reader has:** the merged list (lesson 7), the loop (14), wren, "marked", ranges. All explained again in a clause where used.

**Two threads.** The 5,183 abstracts with "On which clinical questions do studies in the collection reach conflicting conclusions?" from the opening to section 7; three abstracts on breast cancer drawn by hand in 2 and met again in 3 and 4. Then lesson 14's farm question in 8, on its Wikipedia library.

| # | Core idea | Worked instance | Visual | The tempting wrong idea |
|---|---|---|---|---|
| 0 | opening | ten passages for the question, none of use; a second question where the first passage answers | both lists | take more passages |
| 1 | Global question | the same two; all abstracts are too long for one prompt | (opening's) | a better embedding would find it |
| 2 | Knowledge graph | three sentences, by hand | stepper: the graph grows | the graph knows more than the texts |
| 3 | Extraction | the prompt, its output, 60 relations read by hand | relations with ticks, one mistake | the graph is the truth |
| 4 | Entity resolution | three rules, 40 pairs each by hand | pairs joined, right and wrong | nearer in meaning is the same thing |
| 5 | Community reports | one real group, its report | the group drawn | every text is in some report |
| 6 | Global search | one question, all steps | stepper with the real calls | it searches the graph |
| 7 | (not a core idea) how it is judged | 40 questions, both orders, a rival without a graph | bars, both orders | win rate is accuracy |
| 8 | Walking the links | the farm question; 200 questions against search and loop | stepper: weight flows to the town | a chain needs a graph |
| 9 | (short) the bill, an edit | tokens and minutes | bars | |
| 10 | (short) which one when | table | | |

**Left to others:** tables, SQL, query languages for graphs you own (18); the loop (14); keeping an index fresh (19); judging in general (evaluation course).
**Still missing at the end:** the answer that no text holds because it is a count over rows ("how many ...?"): lesson 18.
