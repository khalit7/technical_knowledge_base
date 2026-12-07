# Visuals: built and rejected

Scored as `visuals/choosing.md` says (parameter the reader moves, defaults reproduce a published figure, inputs computable from public data, shows what a sentence cannot, corrects a misconception, measures the page's question, absent from neighbours, form fits the concept). The page's question: what a pretraining-loss number does and does not tell you about a model.

## Built
| Figure | Kind | Why it earns its place |
|---|---|---|
| `kp-hero`: AECI against loss, one panel per lab, with the same-loss runs drawn as thick vertical bars | static scatter, redrawn from the article's Figure 3 | The whole argument in one picture: at one loss, capability still climbs. The vertical runs are the article's own evidence, which its figure leaves the reader to find. |
| `kp-loss` / `kp-aeci`: loss over time per lab, and AECI over time for both | static line charts, Figures 1 and 2 | The data the essay publishes, which no outside page has. The 2026 bend is visible, and the capability panel shows the two labs level while the loss curves differ in shape. |
| `kp-eci`: AECI against Epoch's public ECI for the nine same-loss models | dot plot with Epoch's intervals | The evidence test: the article's examples reproduce on a public index. Nothing on the page is more load-bearing for the verdict. |
| `kp-game`: what a loss cap reads, and the three levers that raise it | static annotated diagram | The gaming argument is structural, not numeric: a diagram shows which stage the number comes from and where the levers sit. |
| `kp-audit`: the four audit scores with their error bars | static chart, Figure 4 | The only measurement behind the alignment claim; drawing the bars shows the first step is inside them, which the article's figure also shows but its text does not say. |
| `kp-gap`: AECI minus ECI against AECI, 31 models | static scatter, derived | Computed here, not in the article: the two indices agree below 150 and part above it (+5.1 for Anthropic's own models, +3.0 for OpenAI's). It sizes exactly how far the unpublished index can be trusted. |

## Rejected
| Idea | Score | Why not |
|---|---|---|
| A loss-cap simulator: set a loss limit, see which models it would have blocked and in what order | 9, build cost high | Tempting, and it would show the GPT-4.5 against o3 inversion. But the two labs' losses are not comparable, so a single slider would teach a false equivalence; the inversion is already exact in the hero figure and one sentence. |
| Perplexity against loss converter (exp of the loss), with the scaling-law floor | 5 | {{Pretraining}} owns the loss and the floor E, and draws the scaling surface. Linked instead. |
| An animation of a cap being lifted and capability jumping | 3 | The jump is a forecast in the essay, not a measurement: an animation would dress a hypothesis as data. |
| Epoch's ECI leaderboard redrawn in full | 4 | Belongs to {{Topic: benchmarks}}, which already compares ECI with Artificial Analysis. Only the overlap with this article's models is drawn here. |
| A timeline of the pacing debate (Pachocki, Amodei, Zvi, Dwarkesh, METR, this post) | 6 | Six dated items a reader can hold in their head; the responses list and the card's dates carry them. A strip would repeat the text. |
| Compute per model against loss, to test the 1e26 claim | 8 if it were possible | No per-model compute figure exists for any 2026 Claude model: Anthropic published one aggregate sentence. Said in the trust section instead. |
