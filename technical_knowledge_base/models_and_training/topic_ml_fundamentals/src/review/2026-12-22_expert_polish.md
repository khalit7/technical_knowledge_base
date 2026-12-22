# Expert check, lesson 0, final polish

Two errors and one broken reference. Every other new text is true and fits.

1. **Section 6, `20_read_k.html`:** "the nearest old one on the picture ... for Sofia, two old messages ... are equally near". False on the picture: an hour is 57 pixels wide, a mark 74 high, so Hugo is 136 from Sofia and Nadia 159. The tie holds only when an hour counts as much as a mark.
   Replace "the label of the nearest old one on the picture has an answer" with:
   "the label of the nearest old one (one hour counting as far as one mark) has an answer"

2. **Section 7, `20_read_l.html`:** "So every result has a floor and a ceiling. The floor is the cheapest answer". A model can score below it; section 3's first guess did, in loss (0.678 against 0.662).
   Replace both sentences' start with:
   "So read every result between a floor and a ceiling. The floor, which a useful model must beat, is the cheapest answer"

3. **Section 1, `20_read_f.html`:** the cut removed the message that "the message" refers to.
   Replace "The person who read the message marked it urgent." with:
   "The person who read Nadia's message marked it urgent."

Checked: the nudge (-0.41, 0.919, 0.055 against 0.056); why only the urgent score's probability − truth counts; the average of slopes; 0.881 twice; 14 and 10 hours; steeper and flatter; the ceiling and the 3 in 10; 8.3 and 1.6; the lesson references.
