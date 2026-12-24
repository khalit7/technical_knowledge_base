# Visuals: Chunking

## Built
| Figure | Section | Kind | Why |
|---|---|---|---|
| the paper as squares of 20 tokens | start | static | what one vector sees, and where the answer is |
| the record of a chunk | 1 | static | what is stored |
| the text on both sides of a cut | 2 | static, real text | the cut inside a word |
| one question scored | 3 | animation, 5 steps | the allowance fills up chunk by chunk |
| first 5 chunks against 1,000 tokens | 3 | static bars | two ways to count, two orders |
| found against tokens read, by size | 4 | static lines | read at equal tokens |
| packing paragraphs | 5 | animation, 5 steps | the algorithm running on the real section |
| found against tokens read, by place of the cut | 5 | static lines | the main result |
| overlap over two real sentences | 6 | static | which chunk keeps the sentence whole |
| place of the orphan before and after | 7 | static bars | the same sentence under each cure |
| late chunking | 7 | animation, 4 steps | the order of steps is the point |
| sentence inside its paragraph | 8 | static, real text | searched unit and handed-over unit |
| mean F1 by what wren read | the answers | static bars | the cut against nothing, the whole paper, the marked paragraphs |
| Cut a paper yourself | tab | widget | any cut, size, overlap, allowance on two papers |

## Not built
- The old 3D stage of a section cut two ways (`retrieval_pipeline/src/parts/28b_sc_chunk.js`): depth carried nothing; the packing animation shows the same in 2D on this lesson's paper, and the CoVoST section is in the workbench. It stays in a closed box in lesson 7's Advanced tab, A1.
