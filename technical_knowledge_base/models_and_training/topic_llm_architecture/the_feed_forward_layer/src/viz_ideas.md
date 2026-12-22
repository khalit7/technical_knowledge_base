# The feed-forward layer: visuals built and rejected

## Lesson 3 (2026-12-22): the Reading tab's visuals
| visual | kind | why |
|---|---|---|
| Loss by kind of token, three wren models (section 1) | grouped bars | the lesson's failure: without feed-forward layers wren is worst at finishing a word, and 18 attention layers do not make up for it |
| The toy layer, seven steps (section 2) | stepper with step list | a process: score, bend, write, on three tokens, then without the bend; every number from toy.py |
| The toy layer as two rules (section 3) | static table | keys and values side by side; the sum of the last column is the output |
| Loss against hidden width, with the two no-feed-forward lines (section 4) | dots and line | three seeds visible, so the reader sees each step is bigger than the spread |
| Where the learned numbers sit, robin and the guest (section 4) | 100% stacked bars | the two-thirds claim, counted |
| Two matrices or three, to scale (section 5) | static diagram | the gated layer's third matrix and the guest's wider F, at a glance |
| One of robin's units: what wakes it, what it writes (section 6) | static card | a key and a value read on a unit drawn at random |
| Readable units by block, robin and the guest (section 6) | bars with the 5% line | the claim and its chance level together |
| Facts still right after removals: own, another fact's, random (section 7) | grouped bars | the claim and both controls side by side |

## Rejected
- A 2D plane with the toy's arrows moving: the toy's arithmetic is clearer as numbers in boxes; the plane added nothing a reader would use.
- A 3D picture of keys as directions: depth carries no information here.
- A heatmap of all 2,048 units of a block: noise; nothing to read.
- Animating the relay through 24 blocks: it belongs to lesson 4; a table of the two windows is enough here.
