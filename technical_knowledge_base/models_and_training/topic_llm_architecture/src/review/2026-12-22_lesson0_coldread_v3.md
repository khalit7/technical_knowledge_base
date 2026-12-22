# Cold read, lesson 0 (text_v3)

Overall: the main line of sections 1 to 5 can be followed on paper without looking anything up. Every toy number I recomputed matches (weights, sums, scores, the optional check). The difficulty rises sharply in section 6, at the bone-over-ball split and the translator.

## Opening: "Lesson 0: start here"
1. LOST AT: None (main line).
2. UNEXPLAINED: "logit lens" is listed as a core idea with no gloss (explained in section 6). The other five names are also bare here, but their sections follow at once.
3. EXPLAIN BACK: A small model called robin is given "The dog wanted the bone, so Tim threw the" and answers "bone" with 0.45 and "ball" with 0.39. "Ball" is a habit from the stories it learnt from; "bone" is specific to this sentence. The lesson follows the sentence through the whole model to see how text becomes numbers and where both answers come from. Robin has 27.4 million learned numbers and the same kinds of parts as larger models.
4. QUESTIONS:
   - "It is built from the same kinds of parts as the models you use every day, only smaller." Will what we find in robin hold in a large model?
   - "The second answer is a habit": how do we know that before looking?
5. MISCONCEPTION: "Bone" and "ball" come from two separate mechanisms, one for the sentence and one for habit.
6. FOLLOW: 5

## 1. The embedding
1. LOST AT: None (main line). Small stumble: "its table has 64 spare rows besides, 4,160 in all" gives no reason for spare rows.
2. UNEXPLAINED: "spare rows" (why they exist); "start" token (what it is for).
3. EXPLAIN BACK: Text is cut into tokens, and each token has an id that picks one row of a table of learned numbers. For robin a row is 512 numbers, which is its width. The toy has three words with rows of two numbers. The same word gets the same row wherever it stands, so robin adds a second learned row for the place. Out come eleven vectors, each knowing only its own word and place.
4. QUESTIONS:
   - "robin always puts a special "start" token in front": why is it needed?
   - "Robin therefore adds a second learned row to each, number by number": does adding not blur the word and the place together? How can the model tell them apart later?
   - "a single one usually has no meaning you can name": do whole rows mean something, for example are similar words given similar rows?
5. MISCONCEPTION: The rows are fixed codes that somebody designed, like the toy's, or a row already holds the word's meaning in this sentence.
6. FOLLOW: 5

## 2. Attention
1. LOST AT: main line, "one table for the vector that asks, one for the vectors it is scored against, and one for the vectors that are averaged." I can parse it, but this is the real mechanism, given in one sentence with no numbers, so I have to guess what multiplying by a table does to the toy's scores.
2. UNEXPLAINED:
   - "Head A (layer 5)", "head B (layer 8)": it is not said whether layers are counted among the eight attention layers or all sixteen (section 3 says "sixteen layers"). Section 5 later puts them in "Blocks 5 to 8".
   - "a fourth table mixes the layer's eight results into one vector": how it mixes.
   - "Stop only head B's look": what is done to stop it (defined only in the last aside of the page).
3. EXPLAIN BACK: A token scores itself and every earlier token with a dot product, softmax turns the scores into weights that add to 1, and the result is the average of the vectors with those weights. In the toy two thirds of the result comes from "bone". Real models first multiply by learned tables, so a token need not look for things like itself. Robin has 64 heads; hiding "bone" drops it from 0.45 to 0.03. Two heads look hard at "bone", but stopping one lowers its probability and stopping the other raises it, so where a head looks does not say what it does.
4. QUESTIONS:
   - "each runs eight attentions side by side, called heads": why eight small ones and not one?
   - "So where a head looks does not tell you what it does with what it finds." How can bringing back "bone" make "bone" less likely? The page says honestly that it did not find out for head A, but gives no idea of how this is possible at all.
   - "a peek at the answer would teach it nothing": is a backward-only rule still needed once training is over?
5. MISCONCEPTION: A high attention weight on a word means the model is about to say that word. The text argues against this, but the toy (weight on "bone", answer "bone") teaches it.
6. FOLLOW: 4

## 3. The feed-forward layer
1. LOST AT: None (main line). The addition "(1, 0) + (1.575, 0.18)" is used before section 4 explains why it is added; "what it had plus what it collected" is just enough.
2. UNEXPLAINED: "GELU" (named only as "a smoother curve").
3. EXPLAIN BACK: This layer handles each token's vector alone. Each hidden unit checks one learned pattern; if the result is positive it writes its own vector, scaled by that result, and if negative it writes nothing. In the toy, unit 1 wakes with 2.395 and writes (1.198, 0), and unit 2 stays silent. The cut at zero makes "if this, then that" possible; without it the layer is one matrix multiplication. These layers hold 61% of robin's parameters.
4. QUESTIONS:
   - "each of these layers has 2,048 hidden units": why four times the width, and why does this part deserve most of the parameters?
   - "Without it, the layer would be one plain matrix multiplication." Why is that bad?
   - "checks it against many learned patterns": do real units have patterns a person can name?
5. MISCONCEPTION: Each hidden unit in a real model stands for a clear, nameable question, like the toy's two.
6. FOLLOW: 5

## 4. The residual stream
1. LOST AT: None (main line). Closest: "Before every layer, and once more at the very end, sits a normalisation, which rescales the copy that is read to a standard size." The phrase "the copy that is read" needs a second reading: the stream itself stays unscaled.
2. UNEXPLAINED: "a standard size" (which size); in the aside, "Each attention layer has four 512 × 512 tables" does not visibly agree with section 2, where each of eight heads has its own three tables.
3. EXPLAIN BACK: Each token carries one vector from start to end, and each layer reads it and adds its result. An attention layer and a feed-forward layer make a block, and robin has 8 blocks with separate numbers. Repeating lets later layers use what earlier ones wrote. Adding lets a layer do little harm and lets the gradient reach early layers directly. Small models missing one kind of layer did worse, though they were also smaller. A normalisation rescales what each layer reads.
4. QUESTIONS:
   - "A sum of many additions keeps growing": does the first row get drowned by later additions?
   - "each reads it ... and adds its result": can a layer remove something an earlier layer wrote?
   - Aside: "Each attention layer has four 512 × 512 tables." How does this fit eight heads with three tables each? Are the heads slices of the big tables?
5. MISCONCEPTION: Normalisation shrinks the stream itself, so the lengths in section 5 should not grow. Or: there is one stream for the whole sentence, not one per token.
6. FOLLOW: 4.5

## 5. The output layer
1. LOST AT: None (main line).
2. UNEXPLAINED: "A real server ... keeps part of it" (which part; sent to another course); "Length 51.7", "82.9" (numbers with no stated use, beyond showing growth).
3. EXPLAIN BACK: The final vector is scored by dot product against one row for each token; the scores are logits, and softmax makes them probabilities. The toy gives "bone" 0.977. Robin reuses its embedding table for this. Over the trip the last token's vector grows from length 1.2 to 82.9, and "bone" scores 8.70 against 8.56 for "ball". Every position makes a guess, but in use only the last matters, and choosing a token is a separate step.
4. QUESTIONS:
   - "also reuses its embedding table (many larger models learn a second one)": why reuse it, and why do larger ones not?
   - "Block 1, feed-forward adds a far longer one": does longer mean more important?
   - "In use, only the last matters": then why compute the others at all? (The earlier tokens are what attention reads, but the page does not say so here.)
5. MISCONCEPTION: The length of what a layer adds measures how much it matters to the answer. Also: the model always outputs its likeliest token.
6. FOLLOW: 4.5

## 6. The logit lens (opening and "The guess forming in robin")
1. LOST AT: None (main line).
2. UNEXPLAINED: "the head whose look at "bone" helps most": section 2 compared only A and B, so "most" is not shown.
3. EXPLAIN BACK: The lens takes the stream after any block and gives it straight to the last normalisation and output layer. It works because the unfinished sum has the same shape as the final one. In robin, early blocks give "little" and "big", "ball" is near the top from block 4, and "bone" is 241st after block 6 and first only after block 8. For 16 other things, "ball" was the first guess after block 6 every time, and the named thing ended first in 8 and second in 8.
4. QUESTIONS:
   - "Before any block, the vector is still the word "the", and that is the guess." Is this because the table is reused? Would it hold in a model with a second table?
   - ""Ball" is near the top, trading first place with "it"": why "it"?
   - "Only the last block puts it first": would a model with more blocks do so earlier?
5. MISCONCEPTION: The model decides on "ball" first and then changes its mind in the last block. (The later part on trust corrects this only partly.)
6. FOLLOW: 4.5

## 6a. "Which layers bring in the word from this sentence?"
1. LOST AT: main line, "Now robin, for the gap between "bone" and "ball". Attention gives +4.44, the feed-forward layers −4.25 and the starting row −0.05." The toy split one word's logit; robin's split is of a difference between two logits. The step (split each logit, then subtract; plus favours "bone", minus favours "ball") is never stated. The sign must be inferred from the table title.
2. UNEXPLAINED: "controls" (as an idea); why the gap is used and not the logit of "bone"; how a sum can be split when a normalisation comes before scoring (aside only). In the aside: "divides by its spread", "for "bone" are +8.45 and −3.54" and the run of averages that follows.
3. EXPLAIN BACK: Because the final vector is a sum, its logit is a sum of one piece from each part. For "bone" minus "ball", attention gives +4.44 and feed-forward −4.25, leaving "bone" 0.14 ahead. With "bone" hidden, attention no longer favours it, so attention brings in the sentence. Feed-forward leans to "ball" even in stories with no throwing, probably because "ball" is about 15 times as common, so it is only partly the throwing habit.
4. QUESTIONS:
   - "Feed-forward: only in part." Then which part carries what "threw" contributes, since hiding "threw" collapsed both guesses?
   - "200 other story openings, no throwing (average) −1.17": why does attention favour "ball" there?
   - "(Its total moves when "bone" is hidden because it reads what attention wrote.)" Then why does feed-forward push harder against "bone" when "bone" can be read?
5. MISCONCEPTION: Attention stands for the context and feed-forward for memorised habit, as two opposing teams. The text warns against it, but +4.44 against −4.25 is what stays in mind.
6. FOLLOW: 3

## 6b. "How far to trust the picture"
1. LOST AT: main line, "a matrix that learns, from many examples, to turn the stream at one depth into the stream at the end." It is not said that the result is then scored by the output layer as before, nor that there is one matrix for each depth; I had to guess both.
2. UNEXPLAINED: "the guest" (called "the guest" before being introduced as one); "the Instruct version"; "Halfway through" (which block); in the asides "ridge regression", "tuned lens", "32-bit precision", "windows".
3. EXPLAIN BACK: In a larger model, "Paris" is only 382nd after 20 of 24 blocks, but that does not prove the answer is made in the last four. The lens reads the middle with a table made for the end. A fitted translator matches the final first guess for 36% of words halfway through the guest, where the plain lens gets 0.3%. For "Paris" it still reaches only 38th, so where it is made is unknown. Something readable is also not proved to be used; for that you must change it and watch the answer.
4. QUESTIONS:
   - "The translator finds it for 36%." Is the translator reading the guess or making it itself? (Answered only in the closed aside, where 21% needs no blocks at all; the main-line figure misleads without it.)
   - "the plain lens already finds the final first guess for 0.3%": why does it work in robin (40%) and fail in the guest? The reason is not given.
   - ""Not readable yet" is not the same as "not known yet"": does this weaken the robin story just told, that "bone" arrives only in block 8?
5. MISCONCEPTION: The translator shows what the model really knows at each depth, so 36% is the true amount known halfway.
6. FOLLOW: 3

## Summary for later
1. LOST AT: None (main line).
2. UNEXPLAINED: nothing new. "it can be read out blocks before "bone" can" is awkward: "read out blocks" reads as a noun at first.
3. EXPLAIN BACK: Text becomes tokens and rows; attention collects from earlier tokens and feed-forward reacts; both add to one sum, which is scored against the vocabulary. "Bone" is read from the sentence by attention. "Ball" is called for by "threw", favoured by feed-forward as the commoner word, and readable earlier. No single place for the habit was found.
4. QUESTIONS:
   - ""threw" calls for it": through which layers?
   - "We did not find one place where the habit lives." Is that usual, or only this experiment's limit?
5. MISCONCEPTION: The habit is stored in the feed-forward layers, in spite of the last sentence.
6. FOLLOW: 5

## What is still open
1. LOST AT: None (main line).
2. UNEXPLAINED: "who chose them" is left open on purpose.
3. EXPLAIN BACK: The pieces are fixed before training and the model gets only ids, never letters. That is one reason good models can stumble over spelling. Lesson 1 covers how the pieces are made.
4. QUESTIONS:
   - "never the letters inside": then how do models spell at all?
   - "The pieces are fixed before training starts": why not learn them with the model?
5. MISCONCEPTION: A model can know nothing about the letters in a word.
6. FOLLOW: 5

## The course
1. LOST AT: None (main line); it is a list.
2. UNEXPLAINED: "past token" in "Keeping less for each past token" (keeping what?); "Mixture of experts", "Hybrids", "Normalisation, residuals and stability", as future titles; "Block lab", "Config calculator".
3. EXPLAIN BACK: Thirteen more lessons and a closing page follow, in three groups: the parts, making it cheaper and longer, and the whole model. Only this lesson is ready. For some of the others an older page exists that assumes more knowledge; others are not written yet.
4. QUESTIONS:
   - "Only this lesson is ready": should I read the older pages now, or wait?
   - "What can replace attention, and what is lost": was attention not the only part that moves information between tokens?
5. MISCONCEPTION: The older pages are the next lessons and can be read straight after this one.
6. FOLLOW: 4.5

# The three places most likely to make a newcomer give up
1. Section 6, "Which layers bring in the word from this sentence?": the jump from splitting one logit to splitting a gap, followed at once by a table of signed numbers under three conditions.
2. Section 6, "How far to trust the picture": a new model, a new tool (the translator) and new percentages in a few lines, with the fact needed to read 36% (21% is reached before any block) in a closed aside.
3. Section 2, from "A real model first multiplies them by learned tables" to "A surprise": three tables, 64 heads and a fourth table with no numbers, then a head that looks at "bone" and works against it, with no idea of how that could be.

# The single change that would help most
In "Which layers bring in the word from this sentence?", do the gap once on the toy before robin: split the logits of "bone" and "dog" by part, subtract, and say in words "plus pushes towards the first word, minus towards the second". The toy already has the numbers: "bone" is 2 + 3.15 + 2.40 = 7.55 and "dog" is 0 + 0.36 + 0 = 0.36, so the gap is 2 + 2.79 + 2.40 = 7.19. Robin's +4.44, −4.25 and −0.05 then read as the same sum, and the table needs no guessing.
