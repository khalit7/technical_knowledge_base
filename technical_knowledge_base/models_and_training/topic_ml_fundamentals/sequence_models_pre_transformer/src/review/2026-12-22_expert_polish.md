# Lesson 13, check of the final polish: four fixes

1. Change [4], section 4 (the 0.84 was my own wording in round 4). 0.84 multiplied eighty times is 9e-7, not 4e-7. At 80 fillers the measured factor is 0.833.
OLD: about 0.84 of the slope is left after every word instead of 0.50. After 80 words that is 4 × 10<sup>−7</sup>
NEW: about 0.83 of the slope is left after every word instead of 0.50. After 80 words we measured 4 × 10<sup>−7</sup>

2. Change [11], section 7. The shares are not almost even: in five untrained networks they run from 0.002 to 0.2. Only the average for the first word is near 1 ÷ 41 (0.017 to 0.037).
OLD: untrained, about 1 ÷ 41, since the 41 words share almost evenly.)
NEW: untrained, about 1 ÷ 41 on average.)

3. Change [9], section 7. The look back in the memory test does multiply and add (compute.py, Reader); only the copying networks use the small one.
OLD: (in our networks from a small network, not by multiplying and adding)
NEW: (in our copying networks from a small network, not by multiplying and adding)

4. Change [25], section 7. Section 6 has three trainings; the table shows the third.
OLD: The test of section 6 once more, with the same training:
NEW: The test of section 6 once more, with its best training (the falling step size):

No error in the other changes. No cut leaves a loose reference.
