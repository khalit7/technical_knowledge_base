# Visual ideas, lesson 0 (2026-12-22)

Chosen (all plain 2D SVG in `parts/23_js_ev.js`; nothing animates, because each figure is a comparison to be read at once, not a change over time):
- `ev-anat`: one request through the four parts of an eval (item, output, grade, score), with robin-grpo's real answer and the rule's highlights (`LTWD.sampleCard` from the world).
- `ev-chain`: the same eval on every checkpoint, bars with the gold stories as a dashed line.
- `ev-three`: one answer, three graders: the rule's pass, the judge's JSON, the person.
- `ev-validf`: paired bars per source, rule passes against judge good, 40 answers each.
- `ev-ex`: one false pass and one false fail, toggled.
- `ev-relf`: four draws of 200 answers per checkpoint as dots, the 800-answer score as a tick.
- `ev-gh`: the no-KL run: rule rate rising to 0.994 with the judge's 3, 1, 0 of 40; below, three-word uses per answer rising from 9.7 to 30.7 against the gold stories' 7.8.

Considered and dropped:
- A stepper through GRPO steps showing the story degrading: the change is the point, but three snapshots in the text and the line chart carry it; the training course's lesson 12 owns the run.
- A 3D view of anything: no depth carries information here.
- A confusion-matrix heat map for the two-by-two: four numbers read better in the text list and the paired bars.

Later lessons might reuse: the paired bars (rule against judge) and the dot strip of draws (lesson 1's intervals).
