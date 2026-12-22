# Cold read, lesson 0, text v1

Read as text only, so figures were judged from their captions and step lists.

## Opening (before section 1)
1. LOST AT: None.
2. UNEXPLAINED: "attention", "feed-forward layer", "residual stream", "logit lens" (listed as core ideas, clearly to come). "joins as a guest in section 6" (which model is not said; harmless).
3. EXPLAIN BACK: A small story model called robin, with 27.4 million learned numbers, is asked for the word after "The dog wanted the bone, so Tim threw the". It says "bone" (0.45), with "ball" close behind (0.39). "Ball" is a habit from the stories it learnt from; "bone" comes from this sentence. The lesson follows the sentence through the model to see how text becomes numbers and where both answers come from.
4. QUESTIONS:
   - "The second answer is a habit": how do we know? (Section 2 answers it with the hiding test.)
   - "It is built from the same parts, in the same order, as the models you use every day, only smaller": the very same parts, given that the course later has lessons on replacements for attention?
5. MISCONCEPTION: That the model has two separate stores, one for habits and one for the sentence, and picks between them.
6. FOLLOW: 5

## 1. The embedding
1. LOST AT: None.
2. UNEXPLAINED: "a special "start" token" (what it is for is not said). "Robin therefore adds a second learned row to each" (added number by number is implied, not said).
3. EXPLAIN BACK: Text is cut into tokens, and each token has an id. The id picks one row from a table of learned numbers; for robin a row is 512 numbers, and that count is the width. Nobody chooses what the numbers mean; training finds them. The same word gets the same row wherever it stands, so robin adds a second learned row for the place. A toy with three words and width 2 will be carried through the lesson.
4. QUESTIONS:
   - "robin always puts a special "start" token in front": why does it need one?
   - "Robin therefore adds a second learned row to each": why does adding the place not spoil the word's own numbers?
   - "all 512 numbers are found by training": do words with similar meaning end up with similar rows? The toy's rows give no hint.
5. MISCONCEPTION: That the row is the word's meaning, fixed for good, rather than a starting point the later parts change.
6. FOLLOW: 5

## 2. Attention
1. LOST AT: main line, mild: "Robin has 64 heads in all, and many of them look mostly elsewhere." We were just told attention runs eight times side by side; that there are also eight attention layers appears only in the chart caption, and blocks come in section 4. I had to guess 8 × 8.
2. UNEXPLAINED: "64 heads in all"; "the fifth of robin's eight attention layers" (figure; layers not introduced yet); "learned tables" (deferred to lesson 2, acceptable). How eight heads' results become one vector is not said.
3. EXPLAIN BACK: Attention gives each earlier token, and the token itself, a share, and brings back the average of their vectors weighted by those shares. In the toy the shares come from dot products followed by softmax, and "the" gets two thirds of its result from "bone". In robin one head puts 0.667 on "bone" from the last "the". Hiding "bone" drops its probability from 0.45 to 0.03 and "ball" rises, so the model really uses it. Attention only reads backwards, and real heads first multiply vectors by learned tables.
4. QUESTIONS:
   - "Score it against each word of "dog bone the" with a dot product": why should "the" match "bone"? In the toy it is only because we chose (2, 0); what makes a real "the" look for a noun?
   - "each copy, called a head, has its own weights": why eight, and how are the eight results put back together?
   - "Now hide "threw": the first guess becomes "cat"": why "cat", when neither "bone" nor "ball" is it? "So "threw" calls up the habit" is quick: "bone" was still visible, yet it did not win either.
5. MISCONCEPTION: That attention finds words similar to the asking word. The toy does exactly this; the correction comes after the numbers have made the impression. Second risk: that the head shown is what produces the answer.
6. FOLLOW: 4

## 3. The feed-forward layer
1. LOST AT: None in the main line. Slight pause at "After attention, the toy's "the" holds what it had plus what it collected": the adding is used here and explained only in section 4.
2. UNEXPLAINED: "a smoother curve (GELU)" (named, enough for now). "61% of robin's parameters" is fine.
3. EXPLAIN BACK: The feed-forward layer treats each token alone. It has many hidden units; each checks the vector against a learned pattern, and if the result is positive it writes its own learned vector, scaled by how strongly it woke. Negative results become 0, so a unit can stay silent, which a plain matrix multiplication cannot do. In the toy one unit wakes and adds (1.198, 0). In robin each layer has 2,048 units, and these layers hold 61% of the parameters.
4. QUESTIONS:
   - "checks it against many learned patterns": what does a real pattern in robin look like? No example is given.
   - "each of these layers has 2,048 hidden units, each reading all 512 numbers": why more units than the width?
   - "the cut is a smoother curve (GELU) instead of a sharp corner": why smoother, and is a unit then ever fully silent?
5. MISCONCEPTION: That each unit has a readable meaning like the toy's "is the first number larger than the second?", or that the units look at other tokens.
6. FOLLOW: 5

## 4. The residual stream
1. LOST AT: main line, mild: "the correction signals of training can travel back along the sum without passing through every layer." I know this as gradients; the paraphrase made me stop to translate, and why a sum allows it is not said.
2. UNEXPLAINED: "Normalisation, 17 of them" (text says one before every layer, which is 16; the 17th is only in the aside). "Rows for places 131,072" (256 places appears only in the aside). "standard size" (standard in what sense is not said).
3. EXPLAIN BACK: Every token carries one vector, and each layer reads it and adds its result instead of replacing it. One attention layer plus one feed-forward layer is a block; robin has 8. Repeating lets later layers use what earlier ones wrote, and adding lets a layer do almost nothing without harm. Small models trained without one kind of layer did worse: 2.28 for the complete one, 2.70 without feed-forward, 3.70 without attention. A normalisation rescales what each layer reads because the sum keeps growing.
4. QUESTIONS:
   - "Layers never replace it": can a layer remove something an earlier one wrote, or does old content pile up for ever?
   - "without attention, where no token can see any other, 3.70": were the three models the same size? The answer (5.8, 2.7 and 4.3 million) is only in the last aside of the lesson, and it weakens the comparison, so it belongs here.
   - "It is needed because a sum of many additions keeps growing": why is a large vector a problem for a layer?
5. MISCONCEPTION: That the stream is one vector for the whole sentence, not one per token; or that normalisation shrinks the stream itself and not the copy the layer reads.
6. FOLLOW: 4

## 5. The output layer
1. LOST AT: main line: "Robin does the same with 512 numbers and 4,160 rows". Section 1 said robin knows 4,096 tokens. The 64 spare rows are explained only in a closed aside of section 4, so a main-line reader sees a contradiction.
2. UNEXPLAINED: "4,160 rows"; "one last normalisation" (not announced before in the main line).
3. EXPLAIN BACK: The final vector is scored with a dot product against one row per token; the scores are logits, and softmax makes them probabilities. The toy reuses its embedding rows and says "bone" with 0.977; robin reuses its table too. Following robin, the last "the" starts at length 1.2 and grows to 82.9 over eight blocks, and "bone" scores 8.70 against 8.56. The chosen token joins the sentence and the process repeats. Every token gets a guess, but in use only the last matters.
4. QUESTIONS:
   - "it too reuses its embedding table for scoring": why is that sensible, and why do larger models learn a second table?
   - "Block 1, feed-forward adds a far longer one": why is the first one so large? It looks important and is passed over.
   - "Choosing one is a separate step": when would one not take the likeliest?
5. MISCONCEPTION: That a longer vector means a surer guess, since length is the only thing the trip figure follows. Also, from the toy, that the answer is simply the word attention looked at most.
6. FOLLOW: 4

## 6a. The logit lens, and the guess forming in robin
1. LOST AT: main line: "After block 6, "ball" leads, and "bone" is only 241st." Section 5 said the head that looked at "bone" is in block 5. If "bone" was collected in block 5, why is it still 241st one block later? Nothing here connects the two.
2. UNEXPLAINED: "among all 4,160 rows" (as above). Whether the last normalisation is applied before scoring is not said.
3. EXPLAIN BACK: The logit lens takes the stream after any block and gives it straight to the output layer. This works because the stream is a running sum with the same shape all the way. In robin the guess goes from "the" to "little" and "big", then "ball", and "bone" comes first only after the last block. With 16 other things in place of "bone", "ball" led after block 6 every time, and the named thing ended first in 8 and second in 8.
4. QUESTIONS:
   - "Only the last block puts it first": what did block 5's look at "bone" achieve?
   - "Before any block, the vector is still the word "the", and that is the guess": is that because the same table is used at both ends? What would it say in a model with two tables?
   - "first in 8 and second, behind "ball", in the other 8": so the model follows the sentence only half the time?
5. MISCONCEPTION: That the model "thinks" of "ball" and then changes its mind; the lens shows what our table can read, not what the model holds.
6. FOLLOW: 4

## 6b. Which parts push for the habit
1. LOST AT: main line: "What is left, 0.14, is the whole difference between 45% and 39%." From the numbers just given, 4.44 − 4.25 = 0.19, not 0.14. The missing −0.05 (the starting row) is only in the closed aside. A reader who does the sum, as this lesson has taught, thinks they misread.
2. UNEXPLAINED: the units of "+4.44" (points of score, never said in the main line); that a score gap of 0.14 gives 45% against 39% (not shown). Aside: "spread".
3. EXPLAIN BACK: Because the final vector is a sum, the score gap between "bone" and "ball" can be split over the sixteen additions. Attention layers together push towards "bone" (+4.44) and feed-forward layers towards "ball" (−4.25), leaving a small gap. The direction held for all 16 things tried. This fits attention carrying words over and feed-forward reacting from training, but it is one model and one kind of sentence, and the credit cannot be split cleanly.
4. QUESTIONS:
   - "the first five take 1.78 back": that includes block 5, home of the head with 0.667 on "bone". Why do those layers push against "bone"? This is the largest open puzzle in the lesson.
   - "each layer reads what the others wrote, so the credit cannot be split cleanly": then what is the exact split worth?
   - "in all 16, attention in total favoured the thing named": yet the named thing lost in 8. Does habit usually win?
5. MISCONCEPTION: "Attention is context, feed-forward is memory", despite the explicit warning; the coloured bars say it louder than the sentence.
6. FOLLOW: 3

## 6c. How far to trust the picture
1. LOST AT: main line: "So we also fitted a translator for each depth: one matrix that learns, from many examples, to turn the stream at that depth into the stream at the end." I follow the words, but why a stream could be in another "language", when every layer only adds to one sum and 6a said the table "can score the middle", needs a stop.
2. UNEXPLAINED: "writes in the language of the final table" (a metaphor, not cashed out); "general model"; the "Instruct" in the caption's "Qwen2.5-0.5B-Instruct" against "Qwen2.5-0.5B" in the text. Aside: "tuned lens", "ridge regression", "32-bit precision", "held-out windows".
3. EXPLAIN BACK: In a larger guest model, "Paris" is only 382nd after 20 of 24 blocks through the plain lens. The lens assumes each block writes in a form the final table can read, which training does not demand. With a fitted translator per depth, the guest's halfway match with its final guess goes from 0.3% to 36%; robin's goes from 40% to 50%. So unreadable does not mean unknown. But a translator can do some of the work itself (21% before any block), and readable does not mean used.
4. QUESTIONS:
   - "nothing in training demands it": then why does robin's stream happen to be readable? Size, or the shared table?
   - "The guest's halfway stream looks empty through the plain lens, and is not": with the translator, where does "Paris" stand after 20 blocks? The example that opened the section is never closed.
   - "To show that the model relies on something, you must change it": is hiding a word enough for that, or are there other ways?
5. MISCONCEPTION: That the lens is useless, or that the translator reveals what the model "really" thinks.
6. FOLLOW: 3

## Summary, What is still open, The course
1. LOST AT: None.
2. UNEXPLAINED: in the course list, "fixed-size memory", "Hybrids", "objectives" (previews, fine). "Block lab, Config calculator" (tabs, fine).
3. EXPLAIN BACK: The sentence is cut into tokens, each becomes a row, blocks of attention and feed-forward add to a running sum, and the sum is scored against every token. The table gives each core idea with the toy's numbers. Robin has 4,096 tokens, width 512, 8 blocks of 8 heads. Still open is who chose the tokens; the model never sees their letters.
4. QUESTIONS:
   - "The pieces are fixed before training starts": fixed how, and why not use letters?
   - "An older page already covers its subject ... but assumes more than this course has taught so far": should I read those now or wait?
5. MISCONCEPTION: That the habit-against-sentence question is settled. The summary does not return to it, though the lesson opened with it.
6. FOLLOW: 5

## The three places most likely to make a newcomer give up
1. Section 6b, the split of the score: the given numbers leave 0.19 and the text says 0.14, and the pushes have no named unit.
2. Block 5 across sections 2, 5 and 6: we are shown a head reading "bone" in block 5, then "bone" is 241st after block 6, and the attention of the first five blocks pushes against "bone". Each fact is clear alone; together they seem to contradict, and the page does not notice.
3. Section 6c, the translator: a new tool, a metaphor ("language") and a table of percentages arrive together at the end of a long lesson, and the "Paris" example is left unfinished.

Smaller, but cheap to fix: 4,096 tokens against 4,160 rows in the main line, and "64 heads" before we know there are eight attention layers.

## The single change that would help most
Tie the block-5 head to the lens in section 6: say in two or three sentences what that head's look at "bone" did and did not do, and why "bone" rises only in the last blocks, or say plainly that this was not tested. In the same place, put the −0.05 of the starting row into the main line so that 4.44 − 4.25 − 0.05 = 0.14 adds up. The lesson's question is "where does "bone" come from?", and this is the point where its own evidence looks inconsistent.
