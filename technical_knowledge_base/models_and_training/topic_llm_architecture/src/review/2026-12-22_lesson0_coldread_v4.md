# Cold read, lesson 0, text v4

Read in order as a learner. Only the prompt and text_v4.txt were opened. I read text, not the drawn figures, so remarks on figures concern their captions only.

## 0. Opening (problem, robin, goals, core ideas)

1. **LOST AT:** None.
2. **UNEXPLAINED:** "the logit lens", "the residual stream" and the other core ideas are bare names here, which is fine for a list. Nothing else.
3. **EXPLAIN BACK:** A small model called robin, with 27.4 million learned numbers, was trained on children's stories. Given "The dog wanted the bone, so Tim threw the", it says "bone" with 0.45 and "ball" with 0.39. "Ball" is a habit from the stories; "bone" is about this sentence. The lesson asks how text becomes numbers and where each of the two answers comes from. It needs only the dot product and softmax.
4. **QUESTIONS:**
   - "It is built from the same kinds of parts as the models you use every day, only smaller." Is what we find in robin also true in a large model?
   - "The second answer is a habit". How do we know that, rather than assume it? (Partly answered in section 6.)
5. **MISCONCEPTION:** That there will be one part holding the habit and another reading the sentence.
6. **FOLLOW:** 5

## 1. The embedding

1. **LOST AT:** None. A small pause (main line) at "robin always puts a special "start" token in front": no reason is given.
2. **UNEXPLAINED:** "special "start" token" (what it is for). In the figure, "same id (263)" is clear.
3. **EXPLAIN BACK:** Text is cut into tokens, and each token has an id that picks one row from a table. In robin the table knows 4,096 tokens and a row has 512 numbers, called the width. Ten tokens plus a start token make eleven vectors. The numbers are found by training, and a single one usually has no meaning. The same word gets the same row, so robin adds a second learned row for the place.
4. **QUESTIONS:**
   - "robin always puts a special "start" token in front". Why?
   - "Robin therefore adds a second learned row to each, number by number, for its place in the sentence." Does adding not blur the word and the place together? What happens to a sentence longer than the number of places?
   - "how many numbers it holds, 512 here, is the model's width." Why 512?
5. **MISCONCEPTION:** That a word has one fixed meaning vector and the numbers are features one could read; or that the figure's two identical "the" lines are what enters block 1 (the place rows are added after).
6. **FOLLOW:** 5

## 2. Attention

1. **LOST AT:** Main line: "one table for the vector that asks, one for the vectors it is scored against, and one for the vectors that are averaged." I can repeat it but not picture it: the toy uses no tables, and nothing shows a table changing a score. I can go on without it. The first real stop is "Do the same in head A only, and "bone" rises, to 0.65": how can bringing back information about "bone" lower "bone"? The next two sentences answer in general terms ("its own learned table, so it can push a word up or down"), but "push a word up or down" is not yet meaningful, since scoring words comes only in section 5.
2. **UNEXPLAINED:**
   - "push a word up or down" (needs section 5).
   - "a fourth table mixes the layer's eight results into one vector" (mixes how?).
   - "What a head writes comes from its own learned table": which of the tables just listed?
   - "Hide the word from every token after it": how one hides a word is given only in the closed sources aside at the end, though the figure caption ("when no later token may read the chosen word") nearly does it.
3. **EXPLAIN BACK:** Attention gives each earlier token, and the token itself, a weight, and returns the weighted average of their vectors. The weights come from dot products passed through softmax. In the toy, "the" gets two thirds of its average from "bone". A real model first multiplies the vectors by learned tables, so a token need not look for something similar to itself; robin has 8 layers of 8 heads. Hiding "bone" drops it from 0.45 to 0.03, and two heads that both look at "bone" have opposite effects on it, so where a head looks does not say what it does.
4. **QUESTIONS:**
   - "each runs eight attentions side by side, called heads". Why several heads and not one large one?
   - "Why A pushes "bone" down, we did not find out." Is a head that lowers the right answer a fault, or useful elsewhere? Why would training keep it?
   - "Hide "threw" instead, and both collapse: the first guess becomes "cat"." Why "cat"?
5. **MISCONCEPTION:** That a high attention weight on a word means the model will say that word (the page fights this well), or that head A is a "do not repeat" head. Also that the average replaces the token's vector: that it is added is said only in section 3.
6. **FOLLOW:** 4. The toy is a 5; the paragraph on tables and "A surprise" are a 3.5.

## 3. The feed-forward layer

1. **LOST AT:** None that stops me. A small pause (main line) at "After attention, the toy's "the" holds what it had plus what it collected": the adding is used here before section 4 gives its reason.
2. **UNEXPLAINED:** "a smoother curve (GELU)": named, not shown, harmless to a PyTorch user. "patterns": what a real pattern would be is never exampled.
3. **EXPLAIN BACK:** The feed-forward layer works on each token alone. Each hidden unit computes a score for its pattern; negative scores are cut to 0, and a positive one writes the unit's own vector times that score. In the toy, unit 1 wakes with 2.395 and adds (1.198, 0), and unit 2 stays silent. Without the cut the layer would be one plain matrix multiplication. In robin there are 2,048 units per layer, and these layers hold 61% of the parameters.
4. **QUESTIONS:**
   - "checks it against many learned patterns". What does a real unit in robin respond to?
   - "Without it, the layer would be one plain matrix multiplication." And why would that be bad?
   - "each of these layers has 2,048 hidden units". Why four times the width?
5. **MISCONCEPTION:** That each unit stands for one clean, nameable pattern, like "is this a toy?".
6. **FOLLOW:** 5

## 4. The residual stream

1. **LOST AT:** None that stops me. Closest (main line): "so the gradient reaches that layer without being squeezed through all the later ones." An engineer who knows backprop can follow, but "squeezed" stands in for the reason.
2. **UNEXPLAINED:** "a standard size" (what size? the answer is only in an aside of section 6). "chat markers" (aside, minor). "there are 256 places" (aside; it implies a maximum length that is never stated).
3. **EXPLAIN BACK:** Each token carries one vector through the model, and every layer reads it and adds its result. For the toy, (1, 0) becomes (2.575, 0.18) and then (3.773, 0.18). One attention layer plus one feed-forward layer is a block, and robin has 8. Repeating lets later layers use what earlier ones wrote; adding lets a layer do nothing harmlessly and helps the gradient. Small models without one kind of layer had a higher loss, much higher without attention. A normalisation rescales the copy each layer reads.
4. **QUESTIONS:**
   - "Layers never replace it: each reads it, works something out, and adds its result." Can 16 additions in the same 512 numbers overwrite or cancel one another? The previous section asked exactly this ("without undoing one another") and the answer stays partial.
   - "The complete one (5.8 million parameters) reached 2.28; without feed-forward layers (2.7 million) 2.70". Would a cut model of equal size close the gap?
   - "rescales the copy that is read to a standard size". Does that lose information, and is the stream itself left unscaled?
5. **MISCONCEPTION:** That there is one residual stream for the whole sentence, not one per token; or that normalisation shrinks the stream itself.
6. **FOLLOW:** 4.5

## 5. The output layer

1. **LOST AT:** None. A pause (main line) in the trip: "Block 1, feed-forward adds a far longer one (why this first one is so large, we did not look into)." It raises a question and drops it.
2. **UNEXPLAINED:** What the lengths 1.2, 1.5, 27.9, 51.7 and 82.9 are meant to tell me. They are defined, but no conclusion is drawn from them.
3. **EXPLAIN BACK:** The final vector is scored with a dot product against one row per token; the scores are logits, and softmax makes them probabilities. The toy reuses its embedding rows and says "bone" with 0.977. Robin does the same: "bone" scores 8.70 and "ball" 8.56, which gives 45% and 39%. One token is chosen, joins the sentence, and the model runs again. Every position gets a guess; training corrects them all, and in use only the last matters.
4. **QUESTIONS:**
   - "also reuses its embedding table (many larger models learn a second one)". Why reuse it, and why do larger ones not?
   - "Always taking the likeliest token, robin goes on". Is that what real systems do? (The next lesson link covers it.)
   - "Length 51.7." Does a longer vector mean a more certain guess, given that the last normalisation rescales it?
5. **MISCONCEPTION:** That the vector's length measures progress or confidence.
6. **FOLLOW:** 5

## 6a. The logit lens, and the guess forming in robin

1. **LOST AT:** None. Slow (main line): "Head A looked back in block 5, but removing its look helps "bone"." I had to return to section 2 to see why this is said here.
2. **UNEXPLAINED:** "241st after block 6, 36th after block 7": the caption says the place is "among all the rows of the table", fine. "a list fixed before looking": the reason it matters is left to the reader.
3. **EXPLAIN BACK:** The logit lens gives the unfinished stream straight to the last normalisation and output layer. This works because the stream has the same shape at every depth. In robin the reading goes from "the" to "little" and "big", then "ball" and "it", and only the last block puts "bone" first. The last block contains head B, whose look helps "bone" most. Over 16 things, "ball" was first after block 6 in all 16, and at the end the named thing was first in 8 and second in 8.
4. **QUESTIONS:**
   - "Only the last block puts it first." If heads look at "bone" from block 5 on, why does it stay 241st so long?
   - "first in 8 and second, behind "ball", in the other 8". So is robin wrong half of the time? Would a larger model be?
   - ""it", which leads after blocks 5 and 7". Why "it" after "the"?
5. **MISCONCEPTION:** That the model "thinks" ball and then changes its mind to bone. The trust section corrects this only later.
6. **FOLLOW:** 4.5

## 6b. Which layers bring in the word from this sentence?

1. **LOST AT:** Main line: "A logit is a sum with one piece from each part, so subtract piece by piece." The reason (the dot product of a sum is the sum of the dot products) is not said, and the toy table's 3.15 and 2.40 are not worked out (they are 1.575 × 2 and 1.198 × 2). I had to do that myself. For robin I would also wonder how this survives the last normalisation; that is in the aside.
2. **UNEXPLAINED:** "one piece from each part" (as above). "200 other story openings": what they look like. "about 15 times as common" is clear.
3. **EXPLAIN BACK:** A logit can be split into what the starting row, attention and the feed-forward layers each contributed. For the toy, all three favour "bone" over "dog". For robin's "bone" over "ball", attention gives +4.44 and feed-forward −4.25, leaving 0.14. Attention favours "bone" only when it can be read. Feed-forward leans to "ball" even where nothing is thrown, likely because "ball" is commoner, so it is only partly the throwing habit.
4. **QUESTIONS:**
   - "The same, "bone" hidden ... −2.79". Why does feed-forward change when only attention was touched? (Answered in the aside.)
   - "Attention: yes. It favours "bone" only when "bone" can be read." But head A lowers "bone": is it inside the +4.44?
   - "200 other story openings ... −1.17". Why does attention also lean to "ball" there?
5. **MISCONCEPTION:** That attention carries the context and feed-forward the memory, as a law. The page says "only in part", but the neat +4.44 and −4.25 stay in the mind.
6. **FOLLOW:** 3.5

## 6c. How far to trust the picture

1. **LOST AT:** Main line: none. Aside: "So 15 of the guest's 36 points came from the first half of its blocks" needs 36 − 21 worked out by the reader, and "fitted one matrix" that finds 21% "before any block" takes a second reading.
2. **UNEXPLAINED:** "the Instruct version" (minor). In the sources aside: "ridge regression", "held-out windows", "32-bit precision" (acceptable in sources).
3. **EXPLAIN BACK:** In a larger model, the lens places "Paris" only 382nd after 20 of 24 blocks, though the model answers "Paris". The lens reads the middle with a table made for the end, and training does not force the middle to be written that way. So a blank reading does not show that the answer is missing. A readable one does not show that it is used either; for that, one must change something and see the answer move.
4. **QUESTIONS:**
   - "We do not know where "Paris" is made." Can anyone find out, and how?
   - "nothing in training forces the middle to be written that way". Then why does it work so well in robin? (40% against 0.3% in the aside, unexplained.)
   - Does the doubt also apply to the robin story just told, with "bone" 241st after block 6?
5. **MISCONCEPTION:** That the lens is useless on large models, or that "Paris" is made in the last four blocks.
6. **FOLLOW:** 4.5 (aside: 3.5)

## 7. Summary, what is still open, the course

1. **LOST AT:** None.
2. **UNEXPLAINED:** In the course list, "Families and objectives", "Config calculator", "Block lab": names of things to come, harmless.
3. **EXPLAIN BACK:** Text becomes tokens, and tokens become rows. In each block attention collects and the feed-forward layer reacts, both adding to one sum, which is scored against every token. "Bone" is read from the sentence by attention. "Ball" comes from "threw", from the feed-forward layers' lean to a common word, and shows earlier in the lens. No single place for the habit was found. Next is who chose the tokens.
4. **QUESTIONS:**
   - "We did not find one place where the habit lives." Is there one in principle, or is it spread out?
   - "That is one reason why models that write good essays can stumble over the spelling of a word." What are the others?
5. **MISCONCEPTION:** Reading the one-line "weighted average over earlier tokens" as leaving out the token itself (section 2 includes it) and the learned tables.
6. **FOLLOW:** 5

## The three places most likely to make a newcomer give up

1. **Section 6b, the split of the logit gap.** A new idea (a score is a sum of contributions), signed differences, and a comparison over three contexts arrive together, and the step that makes it work is stated, not shown.
2. **Section 2, from "A real model first multiplies them by learned tables" to the end of "A surprise".** Three or four tables, 64 heads, and two heads with opposite effects, all before the reader knows how a vector pushes a word's score.
3. **Section 6a, the block-by-block story.** Many ranks and block numbers ("241st", "36th", "blocks 5 and 7"), plus heads A and B recalled from four sections earlier.

## The single change that would help most

In section 6b, work one toy entry before the table: the final vector is (1, 0) + (1.575, 0.18) + (1.198, 0), and bone's row is (2, 0), so its score is 1×2 + 1.575×2 + 1.198×2 = 2 + 3.15 + 2.40 = 7.55. One line then says that a dot product with a sum is the sum of the dot products. It makes the robin numbers readable, and it also explains afterwards what "a head pushes a word up or down" meant in section 2.

Overall: the main line can be followed from start to end by this reader; average about 4.6, lowest 3.5 (section 6b).
