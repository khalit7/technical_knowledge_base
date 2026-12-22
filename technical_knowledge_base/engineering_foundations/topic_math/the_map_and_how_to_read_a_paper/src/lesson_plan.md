# Lesson plan: lesson 22, the closing page (read last)

**Question**: now that you know the pieces, which one does this paper or bug need?

**Kind**: a synthesis page (reference). No new maths: one clause per idea, then the link to the lesson section that owns it. Letters: p the truth, q the model; section 7's third equation uses its paper's letters (p model, q guess), as lesson 20 does. No slogan; it closes with one paragraph that answers lesson 0's question.

**World**: the three-word model after "cat dog cat": scores (2, 1, 0), q = (0.665, 0.245, 0.090), sat came, loss 2.408, step 0.1.

| Section | What it settles | Numbers | Figure |
|---|---|---|---|
| Opening | The DPO loss, every symbol traced to a lesson; one pair by hand: before the update 0.693, after it 0.375 | `compute.py`, dpo | none, two tables |
| 1 The course on one page | One prediction and one update as the skeleton for seven parts; then 21 lessons: question, slogan, one formula, its number | the lessons' own | F1 stepper on `MWD.model` |
| 2 The map | Part of ML to piece of maths to lesson, in the course's order | none | the table |
| 3 Cross-entropy, met four ways | 2.408 four times; where the four stay equal and where they part (averages: 1.658 = 1.040 + 0.618; a different game for InfoNCE) | compute | F2 stepper |
| 4 Curvature, met three ways | q(1 - q) = 0.082 three times; with respect to what, averaged under whom | compute | F3 stepper |
| 5 Four comparisons | methods by what they know of the curvature; likelihood, prior, KL penalty; score function, reparameterisation; standard error, bootstrap, test | the lessons' own | F4 stepper on lesson 10's ravine |
| 6 From a symptom to a tool | six groups of symptoms, first check, lesson | the lessons' own | the table |
| 7 How to read an equation | lesson 1's five steps on LoRA, RLHF with a KL penalty, the ELBO of a VAE | compute | F5: reward against KL with a slider for beta |
| Close | lesson 0's question answered with everything | | |
| Interview | mixed questions, two or more lessons each, closed | | |

**Tempting wrong ideas that the comparisons must kill**
- "The floor plus KL is 2.408": only with the truth taken as one-hot (floor 0). Against the habit 2.408 is one term of an average.
- "2.408 in the partner game is the same loss": same arithmetic, other question; one game certifies nothing.
- "The Hessian is the Fisher information": in the scores yes; in a deep network's weights only the part without the scores' own bending.
- "The error bar of a counted fraction uses q": it uses the truth p.

**Tabs**: Reading, Notation decoder (from the root, plus the ELBO card and a lesson for each symbol), Advanced (from the root: A1 the training step as a table, A2 the attention equation, A3 the rest of "different hats", A4 glossary), Gradient lab (from the root), Further reading.

**Missing pieces** are listed in the hand-off, not taught here.
