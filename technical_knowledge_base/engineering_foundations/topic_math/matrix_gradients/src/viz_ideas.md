# Figure ideas: Matrix gradients

| Idea | Kind | Data | Where | Status |
|---|---|---|---|---|
| Nudge one score, fill one column of softmax's Jacobian | stepper | exact | 1 | built |
| A row of slopes through two Jacobians | stepper | the three-word model | 2 | built |
| One slope table per text, and their sum | stepper | the opening's batch | 3 | built |
| Rectangles that fit, with 5 texts and with 2 | static | exact | 4 | built |
| A bias copied forward, its slopes added backward | stepper | the opening's batch | 5 | built |
| Layer norm down on the left, its slopes up on the right | stepper, bars | exact | 6 | built |
| Values and rates side by side, from the temperature on | stepper | the three-word model | 7 | built |
| Jacobians in 3D; one backward sweep against six forward ones in 3D | 3D stages | the three-word model | A1, A3 and A4 | kept from lesson 5's page |
| Workbench: six layers, own numbers, checked live | control | computed in the page | A5 | kept |
| Layer norm as a projection in 3D | - | - | 6 | not built: four numbers do not fit in three dimensions, and the two checks say it |
| Slider for the batch size in the shape rule | control | - | 4 | not built: two cases show it |
