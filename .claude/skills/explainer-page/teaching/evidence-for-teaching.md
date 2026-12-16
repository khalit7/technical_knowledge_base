# Evidence for how a page teaches

The research behind [teaching-contract.md](teaching-contract.md), made on 2026-12-16 after the RL pages failed Khalid as a newcomer (`audit/rl_learnability_2026-12-16.md`). Two independent research passes, kept here as written (labels: [S] read in the source, [2] from an abstract or secondary summary, [U] from memory, unverified). Part A is the learning-science evidence; part B is what the best teachers of ML and RL actually do. The contract is the rule; this file is why. A local model's view (qwen3.6, consulted the same day) agreed on the main points: one concrete world, the why before the how, PyTorch analogies, failures shown before fixes.

What Khalid's own buddy questions on the old RL pages showed (the real newcomer data, 2026-12-16): he asked what α was where it appeared, what the numbers in a figure were, "what is the setup of the problem?", when the expectation is taken and when it is not, why Q is a lookup and V needs a model, whether a value is compared with the reward next to it, whether the "λ-return" is TD(λ), whether γ = 1 is safe for LLM answers that may not end soon, and asked for Silver's policy-iteration diagram. Every one is a symbol, a number or a setup not explained where it appears, or a core idea never said plainly.

---

# Part A. 
Teaching a technical subject from zero on written interactive pages: what the evidence says

**Evidence labels.** **[S]**: I read it in the source (full text or the author's own chapter). **[2]**: from a secondary summary or abstract. **[U]**: from memory, not checked this session.

**Caveats that apply throughout.**
- Most of the multimedia and cognitive-load evidence comes from short lab lessons with immediate tests. Mayer's medians come largely from his own lab, and independent meta-analyses run smaller. Read the d values as ranks, not forecasts.
- Several effects are strongest when the lesson is **system-paced**. A web page is self-paced, so expect less.
- **This reader** is new to RL but expert in PyTorch, gradients and training loops. Expertise reversal cuts both ways: apply the novice rules to what is **new to him**, and use his strengths (code, the training loop) as the familiar side of every bridge.

## Ranked principles

**1. Guide new ideas; do not leave them to discovery.**
- **Evidence:** Alfieri et al. 2011 (*J. Educ. Psych.*, 164 studies) **[S]**.
  - Unassisted discovery against explicit instruction: d = -0.38.
  - Discovery *with* feedback, worked examples, scaffolding or elicited explanations: d = +0.30.
- **Strength:** high.
- **On a page:** a widget never carries a core mechanism alone. Explain the mechanism, then let him play.

**2. Show a worked example first, then fade it.**
- **Evidence:**
  - Worked-example effect: g = 0.48 (Barbieri et al. 2023, *Educ. Psych. Rev.*) **[2]**.
  - Fading from example, to completion problem, to independent problem (Renkl & Atkinson; van Merriënboer) **[U]**.
  - Expertise reversal (Kalyuga 2007, *Educ. Psych. Rev.*) **[2]**: worked examples stop helping, and can hurt, once the material is known.
- **Strength:** high.
- **On a page:**
  - First, one fully traced case: a 3-state MDP, one value-iteration sweep with every number shown, and code alongside.
  - Next, "you fill in the second sweep's last two cells".
  - Last, a changed problem.
  - Do not explain PyTorch he already knows.

**3. One interacting idea at a time; meet the parts before the mechanism.**
- **Evidence:** Mayer 2021, median transfer d **[S]**:
  - segmenting: d = 0.67 (7/7 tests);
  - pre-training (the names *and characteristics* of components, before the causal explanation): d = 0.78 (10/10 tests).
- **Boundary [S]:** Mayer says pre-training "may not apply" to high prior knowledge, simple material, or lessons that are "slow-paced or under learner control".
- **Strength:** moderate for pages.
- **My inference:** pre-training means meeting state, action and reward concretely in the running example. It does not support an up-front list of terms.
- No tested number exists for ideas per section. Working memory holds about four chunks (Cowan 2001 **[U]**), so one new interacting idea per section is a heuristic.

**4. Cut what is not needed for understanding, including the interesting extras.**
- **Evidence:**
  - Coherence: d = 0.86 (18/19 tests), strongest when the extra material is highly interesting (Mayer 2021) **[S]**.
  - Seductive details meta-analysis, 58 studies: a negative effect (Sundararajan & Adesope 2020) **[2]**.
- **Strength:** high.
- **On a page:**
  - No history, asides or inline citations in the teaching flow; put them in Further reading.
  - No decorative visuals.
  - This is the evidence behind his "more words will not help": cut extraneous words, never explanatory steps.

**5. Put words on the picture, and point at what matters.**
- **Evidence:**
  - Spatial contiguity: d = 0.82 (9/9 tests) **[S]**.
  - Signalling: d = 0.70 (26/28 tests), strongest for low-knowledge learners and complex material, with cues used sparingly **[S]**.
  - Independent signalling meta-analysis (Schneider et al. 2018): retention g = 0.53, transfer g = 0.33 **[2]**.
- **Strength:** high.
- **On a page:**
  - Labels sit on the diagram, not in a legend.
  - Step text sits beside its frame.
  - A symbol keeps one colour across the formula, the code and the diagram.

**6. Make him predict or explain before telling him: this is the quiz replacement, and it is not passive.**
- **Evidence:**
  - Self-explanation meta-analysis, 64 studies: g = 0.55 [0.45, 0.65] (Bisra et al. 2018, *Educ. Psych. Rev.*) **[S]**.
  - Prompted generative activity: d = 0.71 (37/44 tests), "when properly scaffolded" (Mayer 2021) **[S]**.
  - Prediction: surprise at a wrong prediction tracked learning (Brod, Hasselhorn & Bunge 2018, *Learning & Instruction*) **[2]**.
  - ICAP (Chi & Wylie 2014) **[U]**.
- **Conflict:** Barbieri et al. 2023 found that adding self-explanation prompts to *worked examples* reduced their benefit **[2]**. Prompts cost working memory.
- **On a page:**
  - Use few prompts, at decision points: "which state's value changes first?", then reveal.
  - Put none inside a worked example's steps.
- **Honest note:** these prompts are retrieval without a score. If he skips them all, their benefit is gone; plain re-reading does little.

**7. Name the tempting wrong idea, then refute it.**
- **Evidence:**
  - Refutation and dialogue physics videos against clear exposition: effect sizes about 0.79 and 0.83 (Muller, Bewes, Sharma & Reimann 2008, *J. Comput. Assist. Learn.*) **[2]**.
  - Refutation-text meta-analysis, 44 comparisons: g = 0.41 (Schroeder & Kucera 2022, *Educ. Psych. Rev.*) **[2]**.
- **Strength:** moderate to high.
- **On a page:**
  - His likely misconceptions come from supervised learning: labels, i.i.d. data, a fixed target, reward treated as a loss.
  - Show where the wrong model fails in the running example, then give the right one.

**8. Concrete first, then the abstraction, with the bridge kept visible.**
- **Evidence:**
  - Concreteness fading, a systematic review (Fyfe, McNeil, Son & Goldstone 2014, *Educ. Psych. Rev.*) **[2]**; its generality is questioned in a 2020 *Educ. Psych. Rev.* paper **[2]**.
  - Comparing two cases beats studying one: d about 0.50, better when the principle comes *after* the comparison (Alfieri, Nokes-Malach & Schunn 2013, *Educ. Psychologist*) **[2]**.
- **Strength:** moderate.
- **On a page:** the formula comes third, after the behaviour (a widget run) and a plain statement. Map every symbol back to the picture and to a line of code; code is his native concrete form.

**9. Use analogies with their limits stated.**
- **Evidence:**
  - Analogies help when the mapping is made visible (Richland, Zur & Holyoak 2007, *Science*) **[2]**.
  - A single analogy breeds entrenched misconceptions; extra analogies correct it (Spiro et al., CSR Tech. Rep. 439) **[2]**.
- **On a page:** a source-to-target mapping, plus one line on where the analogy breaks.

**10. Open with the problem. A short problem-first attempt helps only with high fidelity.**
- **Evidence:**
  - Productive failure meta-analysis (Sinha & Kapur 2021, *RER*, 53 studies, 166 comparisons) **[S, via Kapur's chapter and Kapur et al. 2022]**:
    - problem solving before instruction beat instruction first on conceptual knowledge and transfer: g = 0.36 [0.20, 0.51];
    - with high fidelity, g = 0.37 to 0.58;
    - procedural knowledge was not harmed;
    - the bias-adjusted g = 0.87 is the authors' own estimate; treat it cautiously.
  - **Fidelity** means: contrasting cases the learner can judge, varied and fixed features, and instruction that builds on his attempts.
  - **Critique:** with high element interactivity, instruction first won on similar and on transfer problems (Ashman, Kalyuga & Sweller 2020, *Educ. Psych. Rev.*) **[2]**. Evidence for solitary readers is thin.
  - **Relevance:** Kulgemeyer lists "emphasis on relevance" among the features of good explanations **[S]**; utility-value interventions (Hulleman & Harackiewicz 2009, *Science*) **[U]**.
- **On a page:** a 2 to 5 minute attempt ("get the agent to the goal; what rule did you use?"), then teach the method against his attempt. Never use this for the densest part of the page.

**11. Orient briefly; save the summary and the comparison for the end.**
- **Evidence:**
  - Advance organisers average small effects, about 0.2 (Luiten, Ames & Ackerson 1980) **[U]**.
  - Ausubel's organiser is a familiar, concrete frame, not a summary **[U]**.
  - Case comparison works best when the principle comes after the cases **[2]**.
- **Strength:** moderate; partly my inference.
- **On a page:**
  - Open with three or four sentences: the problem, the page's one question, and what he will be able to do.
  - Do not open with a field map, a glossary of terms not yet used, or a table comparing methods not yet taught.

**12. Write conversationally.**
- **Evidence:** personalisation: d = 1.00 (13/15 tests), but possibly not for experienced learners or long lessons (Mayer 2021) **[S]**. Independent effects are smaller (Ginns, Martin & Marsh 2013) **[2]**.
- **On a page:** "you" and "we", short sentences.

**13. Revisit an idea by using it again, not by repeating it.**
- **Evidence:**
  - Spacing (Cepeda et al. 2006) **[U]**; retrieval practice (Rowland 2014) **[U]**.
  - Interleaving (Brunmair & Richter 2019, *Psych. Bull.*) **[2]**: g = 0.42 overall; not significant for expository texts; stronger when the categories are similar and the material complex.
- **On a page:** the Bellman equation reappears inside Q-learning, with a one-line recall prompt. Interleave only to tell similar methods apart, such as SARSA and Q-learning.

## What makes an explanation good, and why explanations fail

- **Wittwer & Renkl 2008** (*Educ. Psychologist*) **[U for the wording]**:
  - adapt to what the learner already knows;
  - focus on concepts and principles;
  - embed the explanation in the learner's own activity instead of replacing it.
- **Their 2010 meta-analysis** **[2]**: explanations added little to example-based learning, helped conceptual more than procedural knowledge, and did not beat self-explaining.
- **Kulgemeyer 2018** **[S, as listed in Hörnlein & Kulgemeyer 2025, arXiv 2512.02824]**: clear structure, adaptation, tools for adaptation (examples, analogies, representations), conciseness, relevance, and a follow-up learning task.
- **Leinhardt 2001** **[U]**: an explanation starts from a real question, connects to prior knowledge, and marks its limits.
- **Why explanations fail:**
  - they answer questions not yet asked;
  - they assume knowledge the learner lacks (expert blind spot, Nathan & Petrosino 2003 **[U]**);
  - they create an illusion of understanding:
    - a fluent instructor raised *perceived* learning but not learning (Carpenter et al. 2013, *Psychon. Bull. Rev.*) **[2]**;
    - follow-up tasks cut the illusion, d = 0.69, and low-prior-knowledge learners are the most susceptible (Hörnlein & Kulgemeyer 2025) **[S]**.

## Design rules for a page

1. **Prerequisites first,** linked, never re-taught.
2. **Opening:** a concrete problem and why it exists, the page's one question, and a small attempt or prediction. No summary, glossary or comparison table.
3. **New term:**
   - show it in the running example;
   - name it;
   - define it in one plain sentence;
   - then give the symbol and the code name.
   - Never use a term before this.
4. **One running example,** hand-computable, through the page and the course. Each new idea changes one thing about it.
5. **A section in order:**
   - question;
   - worked instance (visual right, steps left);
   - plain statement;
   - formula, colour-linked to the visual and the code;
   - misconception and refutation;
   - one prediction or explain-why with a reveal.
6. **Code:** short and runnable, using the same numbers as the hand example.
7. **Widgets:** only to answer a question the text has posed, each with "try this, notice that". Animate only when the change itself is the content.
8. **Checking without quizzes:** predict-then-reveal, "explain in one sentence, then compare", "what breaks if...", completion tasks, and the AI buddy asked to probe his explanation. End each section with "you can now..." as a self-check.
9. **Repetition:** a two- or three-line recap after each major section, saying *why* the step was needed. The comparison table goes in the closing synthesis.
10. **Short means** no extraneous material, never fewer reasoning steps.

## Design rules for a course

1. **Order by prerequisites,** with simple *whole* tasks growing in complexity (4C/ID, van Merriënboer **[U]**). Each page solves a small version of the real problem.
2. **Problem first:** the first page of a topic is a problem-driven introduction with one tiny MDP, not a landscape.
3. **Root and comparison pages come after the children,** as synthesis; at the start, a root page carries only an orientation and links.
4. **Fade across pages:** worked examples first, then completion tasks, then prediction before every reveal.
5. **Each page opens by using one idea from the previous page,** and the running example persists across pages.
6. **Interleave on purpose,** only after similar methods exist to tell apart.

## How to test a page before he reads it

1. **Deterministic lints:**
   - terms defined before first use (a term-to-first-use graph);
   - symbols annotated at first use;
   - prerequisites linked;
   - one new idea per section.
2. **Cognitive walkthrough** (Wharton et al. 1994 **[U]**). At each step ask:
   - what must he already know?
   - where was it taught?
   - what will he wrongly think here?
3. **LLM simulated novice, as a gap-finder, not a pass mark.**
   - LLM judges replicated expertise reversal and correlated with teachers' preferences (He-Yueya, Goodman & Brunskill 2024, EDM) **[2]**.
   - **But** capable models leak competence (the "competence paradox", Yuan et al. 2026, arXiv 2601.05473 **[S]**) and abandon simulated misconceptions under any feedback: selectivity was near zero across seven models (Do, Sonkar & Sachan 2026, arXiv 2605.12748 **[S]**).
   - **Mitigations:**
     - give the simulator an explicit list of what it does not know;
     - make it quote the sentence where it got lost;
     - make it explain each section back, with a second model checking against the page;
     - ask for the likely misconception at each step.
4. **Think-aloud with Khalid on the first pages:**
   - judge his explanations and predictions, never his ratings, because ratings measure fluency;
   - writers trained on reader protocols anticipate reader problems better (Schriver 1992, *Written Communication*) **[2]**, so feed his notes back into the authoring rules.
5. **His AI-buddy questions as telemetry:** find where he asks "what is X?" and fix those places.

## Myths to avoid

- **More words, or complete coverage, teaches better.** Extraneous text hurts; missing steps are the real gap.
- **A fluent explanation that feels clear has worked.** Fluency inflates perceived learning (Carpenter 2013; Kulgemeyer; Muller).
- **Animation beats static pictures.** The effects are small: d = 0.37 (Höffler & Leutner 2007) and g = 0.23 (Berney & Bétrancourt 2016) **[2]**. They are larger only when the change itself must be learned. Use a stepper otherwise.
- **Interactivity is good in itself.** Unguided exploration loses (Alfieri 2011 **[S]**).
- **Summary or overview first helps novices.** It helps people who already hold the chunks.
- **Decorative images and fun facts are free.** They have a cost.
- **Self-ratings or likes measure quality.** Video likes do not track explanation quality (Kulgemeyer & Peters 2016 **[2]**).
- **Learning styles.** Matching material to a learner's preferred style is not supported (Pashler et al. 2008 **[U]**).
- **One ordering always wins.** Problem first against instruction first depends on fidelity and element interactivity.

---

# Part B. 
How great teachers teach ML to newcomers, and how to teach RL that way

Read: Silver's 2015 slide PDFs ([teaching page](https://davidstarsilver.wordpress.com/teaching/)), the [Sutton and Barto 2nd ed. PDF](http://incompleteideas.net/book/RLbook2020.pdf), and the pages linked below. **No Silver transcript was found**: Silver claims come from slides; spoken delivery is "from memory, unverified". Quotes were checked against page source.

## 1. Silver's UCL course, lecture by lecture (slides)

Course-wide moves (from the slides):
- **Signposts.** "Last lecture / This lecture / Next lecture" (L4, L5); "In the last lecture we approximated the value... In this lecture we will directly parametrise the policy" (L7). Each method is a rung on one ladder: known MDP (L3) -> unknown, predict (L4) -> unknown, control (L5) -> too many states (L6) -> learn the policy (L7).
- **One small world per lecture, reused within it**, plus a recurring gridworld family (L1 maze, L3 small gridworld, L5 windy/cliff, L7 aliased). Not one world for the course.
- **Numbers plugged into every equation**, and one idea per slide, built in overlays (the AB example appears twice: question, then answer).

| Lecture | Opening and order of ideas | Examples (slides) | Moves worth copying |
|---|---|---|---|
| 1 Intro | "What makes RL different?" (no supervisor, delayed feedback, time matters, actions affect data) -> videos -> reward hypothesis ("Do you agree with this statement?") -> loop drawn bare, then annotated -> state/Markov -> policy, value, model -> taxonomy | Rat example (3 questions); **one maze shown 4 times**: problem, policy arrows, values (-24..-1), model | One world shows each agent component in turn; questions instead of statements; "The future is independent of the past given the present" |
| 2 MDPs | Markov chain -> +rewards (MRP) -> +actions (MDP), **each layer added to the same graph** | **Student graph, about 16 of 55 slides**: sample episodes; returns by hand at gamma = 1/2; v(s) on the graph for gamma = 0, 0.9, 1 | Bellman derived in four lines, then **checked on the picture: "4.3 = -2 + 0.6\*10 + 0.4\*0.8"**, "6 = max {-2 + 8, -1 + 6}"; backup trees one step then two; ends listing the solvers to come (forward hook) |
| 3 DP | "Programming = optimising a program, i.e. a policy" -> evaluation -> improvement -> policy iteration -> "Why not update policy every iteration?" = value iteration -> proofs last | **4x4 gridworld, random policy**: value grids k = 0,1,2,3,10,inf beside greedy arrows; Jack's car rental; shortest path | The picture shows greedy is already optimal at k = 3, which motivates the next method; "start with final rewards and work backwards" |
| 4 MC/TD | MC "the simplest possible idea: value = mean return" -> incremental mean derived -> alpha -> TD -> bias/variance -> AB batch -> unified view -> TD(lambda) | Blackjack, **Driving Home** (MC vs TD arrows), random walk, **AB** | **"TD updates a guess towards a guess"**; MC and TD as one update with different targets; MC/TD/DP backup diagrams side by side, then bootstrap x sample 2x2; pros/cons revisited three times |
| 5 Control | GPI refresher -> "greedy over V needs a model, over Q is model-free" -> **two doors** ("Are you sure you've chosen the best door?") -> epsilon-greedy -> Sarsa -> off-policy -> Q-learning | Two doors, blackjack again, windy gridworld, cliff (picture only) | **"Learn on the job" / "Look over someone's shoulder"**; closing table maps each Bellman equation to its DP and TD algorithm |
| 6 VFA | "Backgammon 10^20 states, Go 10^170... How can we scale up?" -> table is a special case of linear features -> MC/TD as supervised learning on "training data" (4 slides repeat the phrase) -> Baird divergence -> replay -> DQN | Mountain car, Baird, **DQN ablation** (Breakout 316.8 with replay and fixed Q vs 3.2 without), chain walk | Ties RL to SGD the audience knows; shows divergence before the fixes; ablation makes each trick earn its place |
| 7 PG | "directly parametrise the policy" -> value/policy/actor-critic diagram -> RPS -> **aliased gridworld (3 slides)** -> finite differences -> score function -> **one-step MDP first**, then PG theorem -> REINFORCE -> critic -> baseline -> advantage | RPS, aliased gridworld, AIBO, snake | Motivates policies by a case value methods cannot solve; simplest case before general; one summary slide of 6 equivalent forms |
| 9 Explore | Dilemma in 2 lines; 4 everyday pairs (restaurant, ads, oil, games); principles listed up front, then each on bandits, then MDPs | 10-armed bandit, Bernoulli bandits, news front page | Each method fails by a stated criterion before the next ("greedy + optimistic initialisation has linear total regret"); "Which action should we pick?" over a picture of 3 distributions |

From memory, unverified: in the videos Silver restates the lecture's key idea several times, works examples aloud at the whiteboard, and asks the class to vote ("hands up if you think V(A) is 0").

## 2. Sutton and Barto, chapters 1 to 6

- **Ch 1 opens with a story, not a definition:** tic-tac-toe against an *imperfect* opponent. It rejects minimax ("assumes a particular way of playing by the opponent"), then DP (needs the opponent's probabilities), then evolution; then builds the value method: a table of win probabilities at 0.5, greedy plus exploratory moves, "back up" the later state's value to the earlier one. **The TD update appears on page 10, before any formalism.**
- **Ch 2 starts from a contrast:** feedback that *evaluates* the action vs feedback that *instructs* (supervised learning). The bandit is the simplest setting, then the 10-armed testbed. It names the pattern used for the rest of the book: "NewEstimate <- OldEstimate + StepSize [Target - OldEstimate]".
- **Each method gets a boxed pseudo-code** (A simple bandit algorithm; Iterative Policy Evaluation; Policy Iteration; Value Iteration; First-visit MC; Monte Carlo ES; Tabular TD(0); Sarsa; Q-learning). Most algorithms have a numbered **Example** with a figure: 3.1 bioreactor, 3.6 golf, 3.8 solving the gridworld, 4.2 Jack's car rental, 4.3 gambler, 5.1 blackjack, 6.1 driving home, 6.4 "You are the Predictor", 6.5 windy gridworld, 6.6 cliff walking, 6.7 maximization bias. This list is not complete: my text extraction missed some headings (e.g. 3.3, 3.5, 4.1, 6.2). There are 79 exercises in chapters 2 to 6.
- **Second-person framing:** in Example 6.4, "Place yourself now in the role of the predictor"; the reader commits to V(A) before the answer (3/4 vs 0) is explained.
- Silver's examples (driving home, AB, blackjack, Jack's, windy, cliff, random walk) come from the book; the slides are their visual staging.

## 3. Other resources: what works, and what makes it a reference

- **OpenAI Spinning Up, [Key Concepts](https://spinningup.openai.com/en/latest/spinningup/rl_intro.html):** "In a nutshell, RL is the study of agents and how they learn by trial and error." Intuition, definition, optional code; caveats in "You Should Know" boxes; the formal MDP *last*, optional. Stated goal: "Our goal is to teach, not to confuse." No running example, so it reads like a glossary. **[Intro to Policy Optimization](https://spinningup.openai.com/en/latest/spinningup/rl_intro3.html)** derives the gradient from 5 numbered facts (the "log-derivative trick" named), maps each line to PyTorch, and names the misconception: "The loss function means nothing." **[PPO](https://spinningup.openai.com/en/latest/algorithms/ppo.html)** opens with the question ("how can we take the biggest possible improvement step... without stepping so far that we accidentally cause performance collapse?"), then reads the clipped objective by cases: "Advantage is positive... Advantage is negative".
- **Karpathy, [Pong from Pixels](https://karpathy.github.io/2016/05/31/rl/):** one game, one tiny network, 130 lines of numpy. Maps the new onto the known: policy gradients are "exactly the same as supervised learning with two minor differences" (a "fake label" from the sampled action; the loss scaled by the outcome). The whole algorithm in three sentences: "Run a policy for a while. See what actions led to high rewards. Increase their probability." **[Zero to Hero](https://github.com/karpathy/nn-zero-to-hero)**: one vehicle (makemore, character-level LM) carried from bigram to MLP to WaveNet to GPT, each lecture adding one piece. (micrograd starting from a numerical derivative: from memory, unverified.)
- **3Blue1Brown, [Neural networks ch. 1](https://www.3blue1brown.com/lessons/neural-networks):** opens with sloppy handwritten 3s that anyone can read. It defines down on purpose ("all I want you to think is 'a thing that holds a number.'"), gives every number a concrete referent (784 pixels, 10 outputs); weights as a coloured pixel grid before the weighted sum; matrices last. It is honest about the story: "Whether or not this is how our final network actually works is another question."
- **Jay Alammar, [The Illustrated Transformer](https://jalammar.github.io/illustrated-transformer/):** "Let's begin by looking at the model as a single black box", then zooms in level by level, one figure per level. One sentence motivates self-attention ("The animal didn't cross the street because it was too tired"). It goes vectors first, then "now that we've seen the intuition... matrix form". The steps are numbered with real sizes (512, 64, 8 heads).
- **Distill, [Why Momentum Really Works](https://distill.pub/2017/momentum/):** starts from the familiar "heavy ball" picture, calls it incomplete, then does everything on one convex quadratic (split into eigen-directions) with step-size and momentum sliders; each general result extends the case already played with.
- **Bret Victor, [Explorable Explanations](https://worrydream.com/ExplorableExplanations/):** text as "an environment to think in"; reactive documents let the reader "play with the author's assumptions and analyses, and see the consequences". Interaction is optional: the text must still work when read straight through.
- **Hugging Face Deep RL, [MC vs TD](https://huggingface.co/learn/deep-rl-course/unit2/mc-vs-td):** one mouse-and-cheese grid; the same first update in numbers both ways (MC: V(S0) = 0 + 0.1 x (3 - 0) = 0.3; TD: 0 + 0.1 x (1 - 0) = 0.1).
- **Lilian Weng, [A (Long) Peek into RL](https://lilianweng.github.io/posts/2018-02-19-rl-overview/), the contrast:** definitions and Bellman equations arrive in the first sections, equations dominate, there is no running example and no worked numbers, and it has a TOC and bibliography. Some transitions are motivated by failure (MC -> TD, divergence -> DQN). My judgment: **a reference for someone who already knows RL**, not a lesson. All the content, none of the staging.
- **Michael Nielsen, *Neural Networks and Deep Learning*:** the site now says "This book has been taken down"; not retrieved. Its moves (cheese-festival perceptron; sigmoid motivated by a small weight change flipping a perceptron) are from memory, unverified.

**What makes a page a reference rather than a lesson:** definitions before any example; no world the reader tracks; equations without numbers plugged in; no question to the reader; every method presented with equal weight instead of as a fix for a visible failure.

## 4. Recurring techniques (16)

1. **Story or question before definition.** S&B: tic-tac-toe vs an imperfect player. Silver L5: "Are you sure you've chosen the best door?"
2. **One small world per topic, revisited many times.** Student MDP (about 16 slides in L2); Distill's quadratic.
3. **Add one thing at a time to the same picture.** Markov chain -> MRP -> MDP on the same student graph; Zero to Hero: bigram -> MLP -> WaveNet -> GPT on the same dataset.
4. **Plug numbers into every equation.** "4.3 = -2 + 0.6\*10 + 0.4\*0.8"; HF's V(S0) = 0.3 vs 0.1.
5. **Motivate each method by the visible failure of the last.** L6: 10^170 states breaks the table; L7: the aliased gridworld breaks deterministic greedy policies.
6. **A slogan the reader can carry away.** "TD updates a guess towards a guess"; "Run a policy for a while. See what actions led to high rewards. Increase their probability."
7. **Map onto what the reader already knows.** Silver L6: TD as supervised learning on "training data"; Karpathy: PG = supervised learning with a fake label and an outcome weight.
8. **Simplest case first, then generalise.** L7: one-step MDP before the PG theorem; Alammar: one word's vectors before matrices.
9. **Black box first, then zoom in.** Alammar's encoder/decoder zoom; Silver L1: the agent-environment loop drawn bare, then annotated.
10. **Side by side comparison in one frame.** Silver's MC/TD/DP backup diagrams with the 2x2 of bootstrap x sample; Driving Home with MC arrows vs TD arrows.
11. **Make the reader commit before revealing.** S&B 6.4 "You are the Predictor"; Silver's AB slide shown twice (question, then answer).
12. **Name the misconception explicitly.** Spinning Up: "The loss function means nothing."; 3b1b: the edges-to-digits story may not be true.
13. **Ablation as evidence.** Silver's DQN table (replay x fixed target); Distill's step-size and momentum sliders, which let the reader find the failure themselves.
14. **Signpost: where we were, where we are, where we go next.** Silver's "Last lecture / This lecture / Next lecture"; L2's closing list of solution methods.
15. **Formal and proofs last, optional.** Spinning Up's "(Optional) Formalism"; Silver puts contraction proofs at the end of L3 and "(no exam)" extensions at the end of L2.
16. **Let the reader manipulate the assumptions.** Victor's reactive documents; Distill's step-size and momentum sliders.

## 5. How a great teacher would introduce each RL idea

This section is synthesis: the openings and pictures come from the sources cited above. The one-liners in quotation marks are my proposals unless they appear earlier as quotes ("guess towards a guess" is Silver's). PPO (2017) and RLHF postdate Silver's course.

| Idea | Opening example or question | The picture | Order of steps | One-liner | Confusion to address |
|---|---|---|---|---|---|
| Agent-environment loop, reward | "Train a robot to walk when nobody can label the right torques?" (S&B ch 2: evaluative vs instructive feedback) | The loop: agent box, environment box, arrows A_t, then O_t/R_t | Contrast with supervised learning -> the loop -> reward hypothesis as a question | "Reward says how good, not what is right." | Reward is not a per-step label; data depend on the agent's actions (not i.i.d.) |
| Return and discount | Silver's 4 sampled student episodes, returns computed by hand at gamma = 1/2 | A reward timeline with shrinking weights gamma^k | Sum of rewards -> infinite loops break it -> discount -> gamma = 0 / 0.9 / 1 on the same graph | "A reward k steps away is worth gamma^k." | gamma is part of the problem definition, not only a training trick; gamma = 0 makes the agent myopic |
| Value functions | The maze with numbers in every cell (L1) | Grid shaded by v(s); then q(s,a) as four numbers per cell | Many returns from one state -> their average -> v; then one action fixed -> q | "Value = expected return from here, under this policy." | v depends on the policy; v vs q (q lets you act without a model, L5) |
| Bellman equation | "If I know the values of the next states, what is this one worth?" | One-step backup tree over the world graph | Derive from G_t = R + gamma G_{t+1} -> plug numbers (4.3 = ...) -> expectation vs max versions | "Value now = reward now + discounted value next." | Expectation equation (evaluate) vs optimality equation (control); it is a consistency condition, not an algorithm |
| Dynamic programming | Small gridworld under a random policy | Value grid at k = 0,1,2,3,inf beside the greedy arrows | Sweep the Bellman equation -> act greedily -> notice k=3 already gives the optimal policy -> value iteration | "Turn the Bellman equation into an update and sweep." | Needs the full model; it is planning, not learning |
| MC vs TD | Driving Home (minutes, revised at each landmark) | Two arrow sets: MC pulls every prediction to 43; TD pulls each to the next prediction | Mean return -> incremental mean -> swap target -> AB example ("commit: V(A)?") | "TD updates a guess towards a guess." | Bias vs variance; TD can learn mid-episode and in continuing tasks; batch answers differ (0 vs 0.75) |
| Q-learning vs SARSA | Cliff walking: why does SARSA take the safe path? | The grid with both learned paths drawn | Sarsa target uses the action taken -> Q uses max -> epsilon-greedy near the cliff costs SARSA, not Q | "SARSA learns about what it does; Q-learning learns about what it would do greedily." | Q-learning's path is optimal for the greedy policy but performs worse online while exploring |
| Function approximation, DQN | "Go has 10^170 states: where does the table live?" | Network taking s, outputting q(s,a) for all a | Table = one-hot linear -> SGD on TD targets -> it diverges (Baird) -> replay + target net -> ablation table | "Supervised learning on targets it makes itself." | Targets move with w (not a fixed loss); replay breaks correlation; the target net freezes the guess |
| Policy gradients | Aliased corridor: any deterministic policy gets stuck | Two grey cells, 50/50 arrows | Why stochastic policies -> one-step bandit derivation -> log-derivative trick -> REINFORCE -> baseline -> advantage | "Make good actions more likely, in proportion to how good." | The "loss" is not a performance measure; high variance; a baseline does not change the expectation |
| PPO | "How big a step can we take on data from the old policy before it collapses?" (Spinning Up) | Clipped objective vs ratio r, for A>0 and A<0 | Ratio -> unclipped step overshoots -> clip -> read by cases | "Improve, but don't move far from the policy that collected the data." | Clipping removes the incentive to move far; it is not a hard trust region |
| RL for LLMs (RLHF, GRPO) | "A model writes 8 answers to one maths question; 3 are right. Which tokens deserve credit?" | Prompt = start state, each token = action, reward at the end only | Map to the MDP -> reward model from human preferences (RLHF, [InstructGPT](https://arxiv.org/abs/2203.02155)) -> PPO with a KL penalty to the reference model -> GRPO: the group mean replaces the critic | "Same policy gradient; the episode is one answer, the baseline is the group." | Deterministic transitions (append a token); reward hacking; why the KL anchor; GRPO drops the critic ([DeepSeekMath](https://arxiv.org/abs/2402.03300); the abstract says only that it optimises PPO's memory use; "group mean instead of a value model" is from the paper body, from memory, unverified) |

## 6. A single running world

**Evidence first:** Silver does *not* use one world for the course. He uses one per lecture, plus a recurring gridworld family (L1, L3, L5, L7), and imports single-point examples (Driving Home, AB, blackjack) where they make a point better. Copy that: one main world with a few guest examples.

**Recommendation: one gridworld, the "cliff room", grown stage by stage**:
1. **4x4, deterministic, -1 per step:** loop, return, value grid, Bellman equation checked with numbers, DP sweeps (Silver's small gridworld).
2. **Add slippery tiles** (intended move succeeds 80%): expectation in Bellman becomes visible.
3. **Hide the model:** MC vs TD from walked episodes (keep Driving Home and AB as guests).
4. **Add a cliff edge** (-100): SARSA vs Q-learning (S&B 6.6), epsilon-greedy cost.
5. **Grow it:** 50x50, continuous position, or the room rendered as pixels. The table visibly fails, which motivates FA and DQN, with an ablation of replay and target net.
6. **Fog:** the agent sees only its 3x3 neighbourhood, so two corridor cells look identical (Silver's aliased gridworld). Policy gradients and stochastic policies win.
7. **PPO:** large steps on the room's policy collapse it; clipping fixes this.
8. **Bridge to LLMs:** an LM gets the map as a prompt and writes the route as tokens ("R R D D R"); reward 1 if it reaches the goal without falling. State = prefix, action = next token, reward at the end. Sample 8 routes: GRPO's advantage = reward minus the group mean. RLHF: humans pick the "safer-looking" of two routes, and a reward model learns that preference.

**Why:** each stage is one change to a picture the reader holds (techniques 2, 3, 5); each new method answers a failure visible in the same world; values draw as heat maps, policies as arrows.

**Limits:** no continuous actions (Gaussian policies need a guest such as mountain car). Scale in step 5 is imposed, not natural (Atari or Go show necessity better). Long-horizon credit assignment is thin. The gridworld cannot show reward-model hacking or the KL anchor convincingly; use one short real LLM example. Exploration theory is better taught on a bandit.
