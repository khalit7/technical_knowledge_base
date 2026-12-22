# Cold read, lesson 0, text v2

I read the text only, so where I say a figure element is unexplained, I mean unexplained in its caption or the prose. No earlier lessons. The toy arithmetic all checks out (attention weights, the sums, the output scores, and +4.44 - 4.25 - 0.05 = +0.14).

## Opening ("Lesson 0: start here")
1. **LOST AT:** None.
2. **UNEXPLAINED:** The six core idea names are listed bare ("The residual stream", "The logit lens"); acceptable as a table of contents, but no clause says what any of them is.
3. **EXPLAIN BACK:** The lesson sends one sentence through a small story model called robin (27.4 million parameters). Robin continues "The dog wanted the bone, so Tim threw the" with "bone" (0.45) or "ball" (0.39). "Ball" is a habit from the training stories, where people throw balls; "bone" comes from this sentence. The lesson will follow how text becomes numbers and where each guess comes from. I need the dot product and softmax.
4. **QUESTIONS:**
   - "The second answer is a habit": how do we know, before any evidence is shown?
   - "It is built from the same kinds of parts as the models you use every day, only smaller": does what I learn about robin hold in a large model?
5. **MISCONCEPTION:** That "bone" and "ball" come from two separate parts of the model, one for the sentence and one for habits.
6. **FOLLOW:** 5

## 1. The embedding
1. **LOST AT:** None in the main line. Slight pause at "Robin therefore adds a second learned row to each, one for its place in the sentence": "adds" could mean number by number or attached at the end. Section 5 ("enters as its row plus its place's row") only hints at the answer.
2. **UNEXPLAINED:**
   - "its table has 64 spare rows besides": spare for what?
   - "a special 'start' token": why it is there.
   - "The two 'the's": the sentence also begins with "The". Nothing says that the capital makes it a different token.
3. **EXPLAIN BACK:** Text is cut into tokens, and each has an id that picks one row in a table of learned numbers. For robin a row has 512 numbers, called the width. A toy with three words and width 2 is carried alongside. Nobody chooses what the numbers mean; training finds them. The same token always gets the same row, so robin adds a second learned row for the place in the sentence.
4. **QUESTIONS:**
   - "Robin therefore adds a second learned row to each": does adding not blur the word with its place? Why add rather than keep them apart?
   - "longer or rarer words are split into several": who decides the split? (Pointed to lesson 1.)
   - "a single one of them usually has no meaning you can name": then where is the meaning, in the whole row?
5. **MISCONCEPTION:** That a row already holds the word's meaning in this sentence, or that every "the" including the first "The" shares one row.
6. **FOLLOW:** 5

## 2. Attention
1. **LOST AT:** Main line: "A real model first multiplies each vector by learned tables, so what a token looks for, what it can be found by and what it hands over are three different things." The toy never shows this, so I must guess how many tables there are and where each one enters the score and the average. I can go on, but only on trust.
   Second stop, in the figure caption: "The directions are the same for all 16 things we put in place of 'bone'." The 16 things are not introduced until section 6.
2. **UNEXPLAINED:**
   - "a layer mixes its eight results into one vector": how?
   - "Head A (layer 5)", "head B (layer 8)": layer here, "block 5" and "block 8" later.
   - "Hide the word", "Stop only head B's look": the mechanism is only in the last aside of the page.
   - "Other parts may make up for a missing head": which, and how?
   - "'the' is the first one" in the hide-a-word caption: "The" or the "the" before "bone"?
3. **EXPLAIN BACK:** Attention gives each token a set of shares over itself and the tokens before it, and brings back the weighted average of their vectors. In the toy the shares come from dot products and softmax, and "the" takes two thirds from "bone". Real models first multiply by learned tables, so attention is not simply a search for similar words. Robin has eight layers of eight heads. Hiding "bone" takes its probability from 0.45 to 0.03, and of two heads that look at "bone", one helps it and one hurts it.
4. **QUESTIONS:**
   - "Stop only head A's, and 'bone' rises, to 0.65": why would a head that reads "bone" push against "bone"? No reason, or "we do not know", is given.
   - "each runs eight attentions side by side": why eight and not one large one?
   - "Hide 'threw' instead, and both collapse": why does "bone" fall too, if it is copied from the sentence?
5. **MISCONCEPTION:** That a high attention weight means that the word helps the answer (the page fights this), or that attention picks out one word rather than averaging. Also that the asking word matches words like itself, since that is the only version worked by hand.
6. **FOLLOW:** 4

## 3. The feed-forward layer
1. **LOST AT:** None. The small jump is "(1, 0) + (1.575, 0.18)": the adding is used here and justified only in section 4.
2. **UNEXPLAINED:**
   - "a smoother curve (GELU)": named, not described; harmless.
   - "each reading all 512 numbers and writing 512": fine.
3. **EXPLAIN BACK:** The feed-forward layer works on one token at a time. Each hidden unit checks a pattern in the vector, and a negative result is set to 0. A unit that wakes writes its own learned vector, scaled by how strongly it woke. The cut at zero is what allows "if this, then that"; without it the layer would be one matrix multiplication. In robin these layers hold 61% of the parameters.
4. **QUESTIONS:**
   - "These layers hold 61% of robin's parameters": why so many here, and why 2,048 units?
   - "checks it against many learned patterns": what does a real pattern in robin look like? Only "is the first number larger than the second" is shown.
   - "Attention gathers; the feed-forward layer reacts": is softmax in attention not also a kind of "if"?
5. **MISCONCEPTION:** That each hidden unit stands for one nameable pattern or fact in a real model.
6. **FOLLOW:** 5

## 4. The residual stream
1. **LOST AT:** None that stops me. Nearest, main line: "sits a normalisation, which rescales the copy that is read to a standard size". What "standard size" is, and how it is done, is left open.
2. **UNEXPLAINED:**
   - "Normalisation, 17 of them" and its 8,704 learned numbers: what is learned in a rescaling?
   - Aside: "Each attention layer has four 512 x 512 tables". Section 2 suggested three roles; the fourth is not explained.
   - "without being squeezed through all the later ones": "squeezed" is a picture, not a reason.
3. **EXPLAIN BACK:** Each token carries one vector through the model, and every layer reads it and adds its result. One attention layer plus one feed-forward layer is a block, and robin has 8. Adding lets a layer do little harm when it has nothing to say, and helps the gradient reach early layers. Small models trained without one kind of layer did worse, most of all without attention. A normalisation rescales what each layer reads because the sum keeps growing.
4. **QUESTIONS:**
   - "Layers never replace it": can a layer remove something that an earlier one wrote?
   - "A sum of many additions keeps growing": does 512 numbers ever run out of room?
   - "trust the direction, not the size, of the gap": would the gap remain at equal size?
5. **MISCONCEPTION:** That there is one shared stream for the whole sentence, rather than one per token; or that the normalisation changes the stream itself, when it changes only the copy that is read.
6. **FOLLOW:** 4.5

## 5. The output layer
1. **LOST AT:** None. Small pause at "adds a far longer one (why this first one is so large, we did not look into)": honest, but it leaves a loose end in the middle of the main trip.
2. **UNEXPLAINED:**
   - What the lengths (1.2, 1.5, 27.9, 51.7, 82.9) are for. They are defined, but the page draws no conclusion from them.
   - "one last normalisation": the toy skipped it, so its effect on the scores is not shown.
3. **EXPLAIN BACK:** The final vector is scored with a dot product against one row per token in the vocabulary. These scores are logits, and softmax makes them probabilities. The toy says "bone" with 0.977. Robin reuses its embedding table for this; many larger models learn a second table. The chosen token joins the sentence and the process repeats. Every token gets a guess in training, but only the last matters in use.
4. **QUESTIONS:**
   - "it too reuses its embedding table for scoring": why should the table that reads words in also work for scoring them, and why do larger models separate them?
   - "Choosing one is a separate step": when would I not take the likeliest?
   - "Training corrects them all at once": how, if they are in one sentence? (Causal attention is the reason; the link is not made here.)
5. **MISCONCEPTION:** That a longer vector means a more certain or more important guess.
6. **FOLLOW:** 4.5

## 6. The logit lens (opening and "The guess forming in robin")
1. **LOST AT:** None.
2. **UNEXPLAINED:**
   - Whether the last normalisation is applied when reading early. "Skip the blocks that remain, and give it straight to the output layer" does not say.
   - "Head A read 'bone' back in block 5, but its reading did not help": stated again, still without a reason.
3. **EXPLAIN BACK:** The stream has the same shape after every block, so the output layer can score it early. In robin the early guesses are general words after "the", then "ball" comes near the top from block 4, and "bone" is first only after the last block. With 16 other things in place of "bone", "ball" led after block 6 every time. At the end the thing named was first in 8 and second in 8.
4. **QUESTIONS:**
   - "Only the last block puts it first": if "bone" is 36th after block 7, is one block really enough, or was it there in a form the lens misses? (The last part answers this in general, not for robin.)
   - "which leads after blocks 5 and 7": why does "it" come and go?
   - "first in 8 and second, behind 'ball', in the other 8": what separates the two groups?
5. **MISCONCEPTION:** That the model says or uses these early guesses as it goes, or that it "changes its mind".
6. **FOLLOW:** 4.5

## 6b. Which layers bring in the word from this sentence?
1. **LOST AT:** Main line: "The final vector is a sum, so the gap between the two scores can be split over what was added." The step from "the vector is a sum" to "the score splits into parts" needs the reader to see that a dot product with a sum is the sum of the dot products. That is not said, and the toy, which could show it in one line, is not used.
2. **UNEXPLAINED:**
   - "points of score": means logits; the word learnt one section earlier is not used.
   - "a standing lean": understandable after a second reading.
   - Aside: "divides by its spread"; "the last three attention layers give +6.22 and the first five take 1.78 back"; "its average is -3.01, -2.57 and -1.62" (three numbers matched to three contexts by order only).
3. **EXPLAIN BACK:** The gap of 0.14 between "bone" and "ball" is a near balance of +4.44 from attention and -4.25 from feed-forward. Checking other contexts, attention favours "bone" only when "bone" can be read. The feed-forward layers lean towards "ball" everywhere, even with no throwing, probably because "ball" is about 15 times as common in the stories. So "feed-forward holds the throwing habit" is only partly right. This is one model, and credit cannot be split cleanly.
4. **QUESTIONS:**
   - "The feed-forward layers lean towards 'ball' in every row": so where is the part of the habit that depends on "threw"? In section 2 hiding "threw" made "ball" collapse.
   - "The same, 'bone' hidden ... -2.79": why does the feed-forward total change when it never reads other tokens? (Because it reads what attention wrote; not said here.)
   - "credit cannot be split cleanly": then what is the +4.44 worth?
5. **MISCONCEPTION:** "Attention is the context, feed-forward is the memory", the very idea the section tests. The big opening numbers support it and the correction is quieter.
6. **FOLLOW:** 3

## 6c. How far to trust the picture
1. **LOST AT:** Main line: "Compare with the last column. There the translator sees only the current word, so that much is its own guessing." I had to stop and work out what "that much" and "its" refer to. The idea (the 25% and 21% are what the translator reaches with no help from any block, so only the excess over them says something about the model) is not spelt out.
2. **UNEXPLAINED:**
   - "a matrix, learned from many examples": learned to do what exactly, and from which examples, is only in the aside.
   - "the translator after 20 blocks moves it from 382nd to 38th".
   - Main text says "Qwen2.5-0.5B", the caption "Qwen2.5-0.5B-Instruct": same model?
   - Aside: "ridge regression", "tuned lens", "32-bit precision", "held-out windows".
3. **EXPLAIN BACK:** In a larger guest model, "Paris" is only 382nd after 20 of 24 blocks. The lens cannot say whether the answer is absent or stored in another form, because nothing forces the middle to match the final table. A translator fitted for each depth matches the guest's final guess 36% of the time at halfway, against 0.3% for the plain lens. So unreadable does not mean unknown. Readable does not mean used either; to show use, change something and watch the answer.
4. **QUESTIONS:**
   - "closer, but still no answer": so is "Paris" made in the last four blocks or not? The question was asked and is left without a plain "we do not know".
   - "Robin's guess forms in plain view; the guest's does not": why? Size, training, or a separate output table?
   - "Translator, halfway 50%" for robin: is 50% against 25% a lot?
5. **MISCONCEPTION:** That the translator reveals what the model "really thinks", or that 36% is the model's accuracy, when it is agreement with the model's own final guess.
6. **FOLLOW:** 3

## Summary, "What is still open", "The course"
1. **LOST AT:** None.
2. **UNEXPLAINED:** Course list only: "Hybrids", "Mixture of experts" and the tools ("Config calculator") are named as things to come; fine.
3. **EXPLAIN BACK:** A sentence is cut into tokens, each becomes a row, and blocks of attention and feed-forward add to a running sum, which is scored against the vocabulary. "Bone" is read from the sentence by attention. "Ball" needs "threw" and what training left in the numbers, and can be read earlier. No single place was found for the habit. The next lesson asks how the tokens are chosen.
4. **QUESTIONS:**
   - "'Ball' needs only 'threw' and what training left in the model's numbers": how does this fit with the feed-forward lean towards "ball" with no throwing at all?
   - "the model is given only their ids, never the letters inside": can it learn the letters anyway?
5. **MISCONCEPTION:** That the order of the lens (habit first, sentence last) is how all language models work.
6. **FOLLOW:** 5

## Scores
Opening 5; embedding 5; attention 4; feed-forward 5; residual stream 4.5; output layer 4.5; lens 4.5; which layers 3; how far to trust 3; summary 5.

## The three places most likely to make a newcomer give up
1. **"Which layers bring in the word from this sentence?"** The splitting of a score is asserted, not shown, and then a table of eight signed numbers arrives that partly overturns the idea just offered.
2. **"How far to trust the picture".** A second model, a fitted translator, a table of agreement rates and a baseline come within a few paragraphs, and the baseline sentence ("that much is its own guessing") is the hardest on the page.
3. **The second half of attention.** The learned tables get one sentence, followed at once by 64 heads, two kinds of removal, and a head that reads "bone" and hurts it, with no reason or "we do not know why".

## The single change that would help most
Show the split on the toy before robin's numbers. The toy's final vector is (1, 0) + (1.575, 0.18) + (1.198, 0), so its "bone" score of 7.55 is 2 from the starting row, 3.15 from attention and 2.40 from the feed-forward layer. One line of sums the reader has already met makes "+4.44 and -4.25" obvious, and it uses the toy where it is currently dropped.

Smaller fixes, in order: rewrite the "last column" sentence so that it says what 25% and 21% are; say plainly that the reason for head A's effect was not found; reconcile "ball needs only threw" with the lean that is there without any throwing; move or explain "all 16 things" in the section 2 caption.
