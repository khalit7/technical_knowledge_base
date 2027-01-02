# Lesson 13 plan: Steering and editing

Title: **"Steering and editing: can one direction push behaviour, and one change rewrite a fact?"**
Page prefix `it13`. Lesson 13 of the interpretability course. 7 core ideas, one coda.

## Where we are, and the problem
Lessons 2 to 12 read and localised: a probe reads a country from magpie's vectors (lesson 2), patching says which vectors
the answer cannot do without (lesson 5). Both stop at "this is here". This lesson acts: it uses a direction to push
behaviour, and one rank-one change to rewrite a fact, and then asks what else moved.

Opening puzzle on magpie: magpie answers "Q: Which country does Wilbur Crothane live in? A:" with Oranth, and we know
the country is written somewhere because a probe reads it (lesson 2). Can we make magpie answer Vesk for every person,
without telling it so in the prompt? And can we move one person to another town without moving anyone else?

## Core ideas, in order (these are the section headings)
1. **Activation addition**: add a fixed vector to the residual stream at one place, every position, and rerun.
2. **Steering vector by contrast (difference in means)**: the vector is the mean of the activations on prompts that have
   the property minus the mean on prompts that do not (lesson 2's difference-in-means direction, now used to write).
3. **Coefficient and layer**: the two dials; the trade-off between the behaviour and everything else (fluency).
4. **Directional ablation, and its weight form (orthogonalisation)**: remove a direction everywhere instead of adding it;
   the same edit folded into the weights, so nothing is hooked at run time.
5. **The refusal direction**: the same two operations on the guest, a real chat model; refusal rates only.
6. **Rank-one model editing (ROME)**: a key for the subject, a new value, one rank-one change to a feed-forward layer's
   output matrix.
7. **Side effects, and the prompting baseline**: efficacy, paraphrase, neighbourhood, ripple, fluency; and what the same
   change costs when it is only a sentence in the prompt.
Coda: **steering with an autoencoder latent** (lesson 10's autoencoder), against the difference in means.

## Per section

### Opening
Where we are; the puzzle; what he can do at the end; the 7 core ideas by name; names and variables; the verdict rule
(link lesson 1); "you need" links.

### 1 Activation addition
Question: reading says the country is in there; can writing change the answer? Worked instance: one run of magpie on
"Q: Which country does <person> live in? A:", the vector v added at every position but the start token after block 3,
the answer flips to Vesk. Code: 6 lines with a hook. Plain statement; the formula x <- x + alpha R_b v/|v|; why alpha is
in units of the stream's length R_b. The tempting wrong idea: "the model now believes everyone lives in Vesk" (section 7
shows the weights are untouched and nothing else changed; the next prompt is clean again).
Visual: static diagram of the stream with the vector added at every position of one place.

### 2 The steering vector by contrast
Question: where does v come from? Difference in means on world sentences that name a country: Vesk sentences minus the
other seven countries' sentences, averaged over the sentence's tokens. No person question is used, so every test prompt
is held out. Stability: the vector from templates 0..3 against the one from templates 4..7, cosine.
Controls named here: a random direction and a shuffled contrast (the same sentences, labels shuffled).
Aside "Why does a difference in means work?": with features as directions (lesson 2), the mean difference cancels what
the two groups share and keeps what differs, without fitting anything.
Visual: 2D projection of the 256 sentence means at place 3, coloured by country, with the Vesk arrow.

### 3 Coefficient and layer
Question: how much, and where? The slider: alpha from 0 to 1.5 at each place, three curves (the country answer becomes
Vesk, the town answer becomes a Vesk town, the person's job still right) and the fluency line. The finding: a window
where the behaviour is bought cheaply (place 4) and the ends where it is not (place 0, place 6).
Check (skippable): predict whether steering the last block works.
Visual: the slider (coefficient) with the curves and a layer selector, samples of the answer below.

### 4 Directional ablation and orthogonalisation
Question: can we remove a direction instead of adding one? x <- x - d d^T x at every block's input and every write into
the stream. The weight form: every matrix that writes into the stream has its component along d removed, so the model
runs unhooked and is as fast as before; check that the two agree to within floating point.
Visual: static diagram, the projection removed (one vector, its component along d, the residue).

### 5 The refusal direction (the guest)
Question: does this work on a real chat model, for something worth changing? Arditi et al.'s recipe on
Qwen2.5-0.5B-Instruct: difference in means over harmful and harmless instructions at the last token of the chat
template; the layer chosen on a validation split; directional ablation drops the refusal rate on held-out harmful
instructions, activation addition raises it on harmless ones; the weight form does the same. Controls: a random
direction and a direction fitted on shuffled labels. Capability check, so the reader knows the model was not simply
broken. Safety line: refusal rates only, no completion is printed or stored.
"At scale" box: Arditi et al. across 13 chat models up to 72B.
Visual: 2D projection of harmful and harmless instructions with the direction; the refusal-rate bars.

### 6 Rank-one model editing (ROME)
Question: steering is a thing we do at run time; can we change the weights so one fact is different for good?
The feed-forward layer as keys and values (link architecture lesson 3): h = GELU(LN(x) W_in + b_in) is the key side,
out = h W_out + b_out the values. The edit in four numbered steps, each with its number on one fact (Joyce Thaxane,
Brellow -> Quorn): the key k* (the hidden vector at the name's last piece, averaged over 11 contexts), the new value v*
(optimised so the prompt says the new town, with a penalty that keeps the rest of the sentence's distribution),
C = E[h h^T] on ordinary text, and the rank-one update. The one line of linear algebra in an aside.
Visual: static key-and-value diagram of the rank-one update.

### 7 Side effects and the prompting baseline
Question: what else moved? The six checks on 250 facts per seed: efficacy, paraphrase (held-out wordings), other
trained wordings, neighbourhood (20 other people), the job, the two-hop ripple, TinyStories loss. The layer sweep and
the Hase check: does causal tracing pick the layer where the edit works? The prompting baseline.
Visual: before/after table of the checks, and the layer sweep chart.

### Coda: steering with an autoencoder latent
Lesson 10's TopK autoencoder at block 3: look for a Vesk latent (held out), steer with its decoder direction, compare
with the difference in means at the same place, and report honestly if no clean latent exists.

### Summary for later
The 7 core ideas by name with one line each and the measured result; the slogan; other words; what is still open
(lesson 14: diffing against a change we planted).

## Advanced
MEMIT, CAA's contrast pairs and multipliers, representation engineering, persona vectors, AxBench's finding that
prompting beats steering on real models, Makelov's subspace illusion, the numbers behind each verdict, the reproduction
notes (how every number was produced, which script).

## Terms and symbols, with where each is defined
activation addition (s1), steering vector (s2), difference in means (s2, re-defined from lesson 2), coefficient alpha
(s1), place b (s1), directional ablation (s4), orthogonalisation (s4), refusal direction (s5), refusal rate (s5),
harmful and harmless instruction sets (s5), chat template (s5), rank-one update (s6), key and value of a feed-forward
layer (s6), C (s6), efficacy, paraphrase, neighbourhood, ripple, fluency (s7), prompting baseline (s7),
autoencoder latent and decoder direction (coda, re-defined from lesson 10).
