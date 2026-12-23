# The teaching contract

**The goal of every page: Khalid understands the subject deeply and without ambiguity.** He is happy to spend more time; what wastes his time is text he cannot follow, which sends him to other courses or to the AI buddy to decode it. Length is whatever clarity needs. Nothing on a page is padding: every sentence, visual and tab either teaches or is moved out of the way. Agreed with Khalid on 2026-10-23; rewritten 2026-12-16 after the RL pages failed him as a newcomer (`audit/rl_learnability_2026-12-16.md`): "be a good teacher; just increasing the number of words is not going to help me".

The method below comes from two research passes made on 2026-12-16 (the learning-science evidence and how the best teachers do it: Silver's UCL course, Sutton and Barto, Spinning Up, Karpathy, 3Blue1Brown, Alammar, Distill); the evidence and its strength are in [evidence-for-teaching.md](evidence-for-teaching.md).

## The reader, once more
An ML engineer who trains models (PyTorch daily, maths rusty), new to most subjects in this knowledge base. **For each topic, `understand/reader.md` gives his level; most topics are taught from zero** (RL, RAG, data curation, JAX, ML infra, generative and multimodal, and others listed there). Every brief states that level; a page that does not know its reader's level is not ready to build.
- **New ground is taught as new.** He knows supervised learning, gradients, losses and training loops; he does not know the new subject's terms, its examples or its maths. The expert's shortcut (skip to what is different) applies only to what he already knows: never re-teach PyTorch or SGD, always teach the new idea in full.
- He prefers visuals: every core idea gets a picture and a short statement together (Mayer's multimedia principle).
- He reads to understand, not to pass an exam: no scores, no streaks, no flashcards. Questions and small exercises are welcome when they are **always one click to skip** (below).

## Two kinds of page: lessons and references
Every page is one of these, and it says which in `src/README.md`.
- **A lesson** teaches one idea to someone who does not have it yet. Topic roots and children of a from-zero topic are lessons, read in order. A course is a sequence of lessons ([../understand/curriculum.md](../understand/curriculum.md)).
- **A reference** serves someone who already has the idea: maps, comparisons across a field, atlases, benchmarks, recipes, every variant. Paper pages, article pages, tech-news issues, data tabs and a topic's **synthesis page** (read last: the whole field compared on its axes) are references.

A lesson page may carry reference tabs (Advanced, a lab, a data tab) after its Reading tab; the Reading tab itself is the lesson.

## The shape of a lesson (the Reading tab)
1. **Opening, a few lines, no summary.**
   - Where we are: one or two lines on what the previous lesson gave him (its one-liner) and what it could not do.
   - The problem this lesson solves, as a concrete question in the running world ("the agent has to walk this grid without knowing where the cliff is: how can it learn values without the map?").
   - What he will be able to do at the end, in one sentence.
   - **The lesson's core ideas by name** (Khalid, 2026-12-16): "This lesson's N core ideas: ...", the subject's standard names (for DP: the MDP, the Bellman expectation equation, policy evaluation, policy improvement, policy iteration, value iteration). The summary for later repeats the same numbered list, so the names are what he remembers the lesson by.
   - "You need" links to the lessons it assumes. No list of new terms, no comparison table, no map of methods not yet taught, no "idea in one screen" summary at the top: these come at the end.
2. **The core: one idea at a time, in the subject's own order.** Each section answers one question and introduces about one new interacting idea (a heuristic from working-memory limits, not a measured number). **Named headings** (Khalid, 2026-12-16): a section that teaches a core idea with a standard name has the name as its heading, then the plain question ("Policy improvement: a better policy from the values"); the previous section's closing line sets up that question; the first thing under the heading is a one-line definition of the name in a small highlighted box, then the worked instance. The section menu shows the names. A section with no standard name keeps a plain heading. Within a section:
   1. **The question**, motivated by a visible failure of what came before (the table that cannot hold 10^170 states; the deterministic policy stuck in an aliased corridor).
   2. **A worked instance with every number shown**, on the running world, with its visual on the right (split layout). The setup of every figure is stated before its first step: what the grid is, what the numbers on it are, what the colours mean.
   3. **The idea in plain words**, then a one-line slogan he can carry ("TD updates a guess towards a guess").
   4. **The formula last**, every symbol defined where it appears, numbers plugged in to check it on the worked instance, and the same names and colours as the visual. Show the code form (20 lines of NumPy or PyTorch) with the same numbers when the algorithm is a core one.
      - **The quantity before its derivative** (Khalid, 2026-12-23): before a gradient, an update or a bound of some quantity, write how the quantity itself is calculated, with its numbers (J = Σ probability × reward = 0.7), then move the parameter a little and recompute it, then give the gradient. A sentence such as "J is the average return" is not enough.
      - **An algorithm is shown running, not only its key formula** (Khalid, 2026-12-23): when a method is a loop (PPO, DQN, a training step, a scheduler), teach its key pieces, then walk one full iteration on real data small enough to see whole: what is produced, exactly what is stored per item and why (and what is not), what is computed once, what is recomputed every step, what is thrown away. An experiment that runs the loop comes after it.
   5. **The tempting wrong idea and why it is wrong**, when there is one, especially the ones carried over from what he knows (a reward is a label; samples are independent; the target is fixed; the policy-gradient "loss" measures performance).
   **The main line and the asides** (2026-12-16, RL pilot): the main line of a section is the question, the worked instance, the idea, the formula and the recap. A proof, a condition's justification or a digression goes in a closed one-click aside titled "Why ...?" (styled like the checks), with a one-sentence claim left in the main line ("Greedy on a policy's values is never worse than that policy; why: one click"). Answering every reader's "why?" inside the main line made the pilot's sections harder, not easier ([../lessons.md](../lessons.md)).
   6. **A check he can choose to do**: a prediction before a reveal, "explain why in one sentence, then compare", "what breaks if ...", or a small completion exercise (fill the last two cells of a sweep). Always one click to skip, the answer one click away, nothing scored or stored. Never in the middle of a worked example's steps. About one per major section.
3. **Recap and close.** After each major section, two or three lines: what we now have and why that step was needed. At the end of the lesson:
   - "You can now ..." (what he can do, concretely);
   - **the summary for later**: the core idea in one sentence, the formula, the comparison table of this lesson's methods and the new terms with one line each. This is the "in one screen" material, placed where it consolidates instead of where it overwhelms;
   - what is still broken, which is the next lesson's opening question.
4. **The application lens**, when the topic has one he is learning it for: a short box after each core algorithm (for RL: "In an LLM": state = prompt plus tokens so far, action = next token, reward at the end; the same update written for tokens on the topic's one LLM example; where it is used today; where it does not apply and why). Two or three plain sentences, not a second lesson: a named algorithm or formula the course has not taught yet goes to Advanced or the lesson that owns it, with a one-line pointer ("lesson 8 shows how").
5. **Advanced** (a tab, or closed blocks for short items): variants, proofs, derivations, edge cases, history, provenance and reproduction notes, benchmark numbers. Everything true and useful that is not needed to understand the core.
6. **Further reading** last.

## The shape of a reference page
Opens with the answer (the core idea, the hero figure, the comparison in one screen), then the detail by axes, as before: [../page-kinds/paper.md](../page-kinds/paper.md), [../page-kinds/article.md](../page-kinds/article.md), [../page-kinds/tech-news.md](../page-kinds/tech-news.md), [../page-kinds/topic-root.md](../page-kinds/topic-root.md) (the synthesis page). A reference may assume the lessons it follows and links them for anyone who needs the idea taught.

## How terms, symbols and numbers are introduced (lessons)
- **Show, name, define, then symbolise.** A new term appears first in the running example (the thing it names, visible), then gets its name, a plain one-sentence definition, then its symbol and its name in the code. It is never used before that point on the page.
- **Every symbol is defined where it first appears on this page**, even if an earlier lesson defined it (one short clause: "α, the step size, 0.1 here"). Re-defining a foundation in a clause at its point of use is not repetition; it is what lets each lesson be read.
- **Every number in a figure says what it is** on the figure or in its first step ("the blue numbers are the agent's current value estimates V(s)").
- **No citations, years, author names, reproduction notes or "derived / illustrative" labels inside a teaching sentence.** They go in a sources line at the end of the section or in Advanced. Provenance rules still hold ([../evidence/sourcing.md](../evidence/sourcing.md)); they just do not interrupt the explanation.
- **One running world**, small enough to compute by hand, used across the whole course: each lesson changes one thing about it (a slippery floor, a hidden model, a cliff, too many states, fog). Guest examples are welcome when they make one point better (Silver's Driving Home for TD), and are introduced as guests.
- **Map to what he knows**, with where the analogy breaks: a TD target is a regression label behind a stop-gradient, except that the label moves as the network learns.

## Page layout: text on the left, visuals on the right (standing rule, Khalid, 2026-11-06)
Every page, every tab, from the Attention Is All You Need trial:
- **A section with a visual is two columns**: the explanation on the left, its visual on the right (a 3D stage, a 2D diagram, chart, animation, stepper, slider widget or real image), sticky while the section is read. On screens under 1100 px the visual sits at the top of its section (an animated stage stays under the section nav while its steps are read).
- **A section with no visual is full width.** Never invent a visual to fill the right column.
- **The visual is explained, never left to be read on its own.** An animation or stepper has its steps written out on the left as a numbered step list (`ol.sx`), the current step marked and each item clickable; a static figure has its caption and the sentence that uses it. Its first step says what is drawn.
- **2D by default; 3D only when depth teaches (Khalid, 2026-11-19).** Use a 3D stage only when the third dimension carries information the reader needs and the 3D view makes the idea faster to grasp or harder to misread than a flat figure would: a tensor's shape and which axis an operation runs along, many matrices or heads at once, stacked layers whose count or order matters, a GPU or memory topology, real data drawn as heights, two architectures side by side on the same input. Never 3D for looks, for a schematic map of named boxes, for a flowchart or pipeline whose steps read the same in a row, or because the page "should have one". Curves, scatters, log axes, heatmaps, tables, timelines and grid worlds stay 2D.
- **In a lesson, one mechanism per visual.** A visual that compares many methods at once belongs in the summary at the end or on the synthesis page, after each method has been taught.
- How to build it: [../visuals/three-d.md](../visuals/three-d.md) (renderer, stage, step list) and [../visuals/mechanics.md](../visuals/mechanics.md) (the layout classes).

## Length: what clarity needs, nothing more
There is no word or minute budget, and no pressure to be short. A lesson is as long as its steps of reasoning need; what is cut is only what does not explain (asides, history, interesting but irrelevant facts, decoration: the coherence and seductive-details findings). Never cut a step of the explanation to save words.
1. **Knowledge ledger.** Before rewriting an existing page, list every knowledge unit it holds (a claim, a number, a mechanism step, a caveat, a source) in `src/ledger.json` (`html_utils/ledger.py init` drafts it).
2. **Label each unit**, exactly one of:
   - `core`: needed to understand the subject; in the lesson;
   - `depth`: true and useful, not needed to understand the core; in the Advanced tab or a closed block;
   - `owned:<page path>`: another page owns it; replace it with a link, only after checking that page carries the unit with its caveats (if not, move it there first); a topic's synthesis page may own the cross-page comparisons;
   - `volatile`: a dated product, price or news fact; goes to tech news or the provider page;
   - `fat`: a wind-up, filler, chronicle that teaches nothing, a widget instruction or question stem from the old page, or prose that a visual now carries. A recap written for teaching is not fat. An example, a fact, a number or a technical detail is never fat, however hard or off the core path it is: it moves to a closed aside, Advanced or its owner (Khalid, 2026-12-16: nothing technical is dropped because it is difficult). Fat is only navigation, duplicates and filler.
3. **Delete only fat.** Everything else survives somewhere. When a section is retired because another page now carries it, its units are labelled `owned:<page path>` with a key found on that page, never `fat` because the section was removed.
4. **Check the ledger after the rebuild** (`html_utils/ledger.py check`): every non-fat unit is found on the page, in its Advanced tab or at its owner.
5. **Record the judgement** in `src/README.md`: core reading time before and after, and why that length is what clarity needs.

## Writing rules
- **A step list is the only explanation of its animation.** The paragraph beside it does not repeat the steps.
- **Every number a figure shows also appears in its caption, its steps or a closed data table**, so readers and the AI buddy can cite it.
- **Each core paragraph has a distinctive opening**, stable enough to anchor the buddy's marks (they re-anchor by a block's opening text). In a lesson it may open with the question it answers.
- **Conversational and concrete**: "you" and "we", short sentences, the running world named. One idea per paragraph.
- **No glossary at the top and no on-page "ask" buttons**: the AI buddy's highlight-and-ask does that. Terms are defined at first use; the list of new terms sits in the lesson's summary for later.

## Checking a lesson before it is published
A lesson is not done when it passes the mechanical checks; it is done when a newcomer can follow it. [../build/review.md](../build/review.md) gives the procedure:
1. **Term order**: every term and symbol defined before its first use (the script in `build/review.md`).
2. **The cold read**: a fresh model told exactly what the reader knows and does not know reads the lesson in order, quotes the first sentence where it got lost in each section, explains each section back, and names the misconception it would form; a second model checks the explanations against the page. Every lost point and wrong explanation is fixed or answered on the page.
3. **The expert read**: a separate reviewer checks every claim, number and formula for correctness.
4. **Khalid's reading is the final check**; his buddy questions on a page show where it still fails, and they feed back into these rules.

## Choosing a visual: by what the concept is
| Kind of concept | Visual |
|---|---|
| Structure or layout (an architecture, a memory hierarchy, a protocol's parties, a grid world) | Static annotated diagram, labels on the figure |
| A process (a request's path, a training step, a backup sweep) | A step sequence that plays when in view, its steps written out as a step list on the left |
| A change over time that is itself the point (values spreading over sweeps, a cache filling, weights moving) | Animation that plays when scrolled into view, with step and scrub controls and its steps written out on the left |
| Spatial structure where depth carries information (tensor shapes, many heads or matrices at once, stacked layers whose count matters, a GPU grid, a weight matrix as heights) | A 3D stage, only if it beats a flat figure for understanding ([../visuals/three-d.md](../visuals/three-d.md)); otherwise a 2D diagram |
| How a result depends on a parameter | One slider, with a question asked before it is moved, defaults landing on a published figure where one exists |
| A method against the one it replaced | Before/after on the same input (the DeepSeek MLA pattern); in a lesson, after both have been taught |
| A real object (hardware, a paper's own figure, a real UI or log) | A real image |
| Something a sentence says completely | Nothing; text |
| Decoration | Nothing, ever |

The evidence: animation beats a well-made sequence of static steps only slightly on average (Höffler and Leutner 2007; Berney and Betrancourt 2016). It earns its cost when the change is the content and the reader can take over the pace (Tversky et al. 2002; Rey et al. 2019 on segmenting). Interactivity without guidance teaches less than explanation (Alfieri et al. 2011): a widget answers a question the text has asked, with "try this, notice that". Khalid chose autoplay (2026-11-06): an animation plays by itself once in view, and the reader can stop it on any step; so every animation stays segmented into explained steps with controls.

Rules for every visual (Mayer's coherence, signalling and contiguity principles):
- **A one-line title saying what to notice**, not a name ("Values spread one cell per sweep", not "Value iteration chart").
- **Labels on the figure**, not in a legend; the explaining sentence right beside it.
- **One highlight colour per page for the thing being taught**, used for the same term in the prose, the formula and the code.
- **One owner per concept for reference visuals.** The page that owns a concept has the single best reference visual of it; other references link to it. A lesson may draw its own small picture of an idea it uses, on its running world, when the reader needs it there.

## Images
- **Hand-built SVG** is the default for mechanisms: it matches the page's colours and notation, themes, animates and diffs.
- **A paper's own figure** when the figure is the reference people cite: redraw it, or embed it with its source and licence named under it.
- **Photos** (hardware, a die shot, a rack) from Wikimedia Commons or another licensed source, credited with author and licence.
- **AI-generated images never for a mechanism**: they draw plausible wrong labels. At most a non-technical illustration, and rarely.
- Images are files in the page's `img/` folder, WebP, small (under about 200 KB each), referenced by relative path, with `alt` text that says what the image shows.
- Each image is credited under it (author, licence, link) and listed in `img/CREDITS.md` (file, title, author, licence, source URL); download with `curl`, convert with `cwebp -q 80 -resize <width> 0`. Licences: CC0, CC BY, CC BY-SA, public domain, or a vendor press image whose terms allow reuse with credit; never an image of unknown licence. One to four per page at most; if no suitable licensed image exists, say so rather than substituting.
- **When to use a real image (Khalid, 2026-10-29): never forced, always when it adds something new.** An image earns its place only if it shows something the prose and the SVGs on the page do not: what the real object looks like, its scale or layout, a real output, or the figure people actually cite.
- **Place it where the text talks about it**: in the right column of that section (split layout), with a caption that says what to notice, not just what it is.

## Sources
The research behind this file: [evidence-for-teaching.md](evidence-for-teaching.md). Mayer, *Multimedia Learning* (3rd ed., 2020, and the 2021 principles chapters); Pashler et al. 2008 (learning styles); Höffler and Leutner 2007; Berney and Betrancourt 2016; Tversky, Morrison and Betrancourt 2002; Rey et al. 2019 (segmenting); Kalyuga 2007 (expertise reversal); Fyfe et al. 2014 (concreteness fading); Victor 2011 (explorable explanations); Alfieri et al. 2011; Bisra et al. 2018; Sinha and Kapur 2021; Muller et al. 2008; Wittwer and Renkl 2008.
