# Visual ideas, lesson 14 (model diffing)

Used (one per core idea, chosen by what the concept is):
- Opening: the three models (static diagram): one base, two fine-tunes, what each adds.
- 1 Model diffing: the answer key (static table): F, R, P1, P2, P3 and whether the control has each.
- 2 Output and weight diffs: per-block relative weight change bars, planted fine-tune against the control, seeds as dots.
- 3 Activation diff: relative change per token label, block selector, planted against control.
- 4 Crosscoder: histogram of the relative decoder norm D (log counts), crosscoder, pair and seed selectors; chat-only bin shaded.
- 5 Artefacts: latent scaling scatter (nu_eps, nu_r) of L1 chat-only latents coloured by what they fire on, with Minder's box; counts table.
- 6 Transfer: normalised rebuild error per label, three models.
- Guest: its D histogram and the label sorts.
- Summary: planted-against-found table (method by planted change, plus its claims on the control).

Considered and dropped: an animation of crosscoder training (the change over training is not the point); a 3D view of decoder rows (depth carries nothing).
