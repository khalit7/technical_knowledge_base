# Lesson 12 (Convolutional networks): the plan

2026-12-22. Course plan: `../../src/course.md` (row 12); world: `../../src/world/README.md` (the photos: `photos.py`). Numbers: `out/*.json` from `compute.py`. Needs lesson 7 (units, layers, ReLU) and lesson 8 (normalisation, the residual connection); Math 5 in a clause.

## Opening
Is this parcel torn? Two networks, the same 4,000 photos: 33,025 numbers get 86.5% on new photos and 67.1% when the parcel stands 3 pixels to the right; 1,265 numbers get 99.0% and 98.7%. What does the small one know?

## Sections: question / instance / idea / wrong idea / figure
1. **A picture is a grid**: the count 33,025 by hand; the tear on the left and on the right are other weights; trained on tears on the left, 3.4% found on the right. Wrong idea: a network sees as we do. Figure: one photo at two places; eight photos.
2. **Filter**: 6 x 6 photo, nine weights 2 on the slant and -1 beside it: 4, -2, 6, 0. A unit with a small window. Figure: stepper.
3. **Weight sharing**: 10 against 592; the 6 moves with the tear (equivariance). Two beliefs are the price. Wrong idea: the answer no longer depends on the place. Figure: photo and map, before and after.
4. **Channels, padding, stride**: a second-layer filter over two maps by hand (9 - 1 - 6 = 2); 80 + 1,168 + 17 by hand; shapes. Figure: the shapes to scale; six pixels.
5. **Pooling**: where to whether; four networks on the test of section 1; accuracy against shift. Wrong idea: never minds a shift. Then **Was it a fair race?** (not numbered): five cures, augmentation, number of photos.
6. **Receptive field and depth**: 3, 5, 7, and 8 with pooling; one, two, three layers with equal weights; four known networks; lesson 8's shortcut; where BatchNorm sits. Figure: stepper.
7. **Transfer learning**: envelopes near, between and far from the parcels, bring the photos to the network (a negative turned round, pale photos stretched), test it as it is, then train: four ways, on photos left as they are (40 photos in the main table, 20 to 400 in a box); prepared photos beat every training on 40; real photographs (SimCLR paper, table 8). Wrong idea: a trained network can only help. Figures: the envelopes, curves, the learned filters.
8. **Convolutions today**: three places; the vision transformer as network A's problem again; a table of cases.
**Build it**, **Summary**, **Interview**.

## Advanced
A1 sizes and receptive fields in general; A2 a convolution as a matrix; A3 1 x 1, grouped, depthwise, dilated; A4 why invariance is only approximate; A5 details of the known networks; A6 the runs, with spreads.

## Words
"Base" for bias, "score" for logit, "slope" for gradient, as in the course. "Map" for feature map. "Slanted", not diagonal. Letters only in $x$ + f($x$) and in the Advanced tab.

## Departures from the world's table
The world's `numbers.json` trains with step size 0.003 and 25 passes (four runs): network A 77.2% and 60.3%. This page uses 0.001 and 50 passes, the recipe that is better for network A, and ten runs.
