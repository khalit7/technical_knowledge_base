# Lesson 6 expert review, round 6 (last)

**No errors.**

Checked:
- **The bound:** (2^31 − 1)(2^32 − 1) + 2^31 − 1 = 2^63 − 2^32, which is under 4P = 2^63 − 4. In this draw 3.92P / 4P = 0.98, so the largest A is 0.98 × 2^31.
- **Toy and box:** the toy and the "in practice" box (pairwise, not min-wise) are right. The reconstruction code matches a5_bug.py.
- **Main line:** 0.788 against 0.335, and 0.707 against 0.712, match bug.json. 2,184, 971 and 973 are right.
- **Section 4:** 77%, 92% and 21% at 0.75, 0.8 and 0.6.
- **Sparrow:** every value matches sparrow.json: +0.0252, 0.0114, 2.21; +0.0309, 2.22; +0.0240, 0.01025, 2.34; −0.179, 0.515, −0.35; +0.084, 0.653, 0.13; −0.598, 0.572, −1.05; −3.10, 2.21, −1.40.
- **Section 7, (a) to (d):** consistent with FineWeb2 section 4.5. That covers the "artificially upsampling" unique, low-quality pages, the U shape, and the weights 10, 1 and interpolation.

Wording (optional):
1. "about half of them picked the same shingle as their minimum on any page": write "on average over pages". The share varies a lot from page to page (sd about 0.23).
2. "compare ... on a sample of candidate pairs", but the averages quoted are for removed pages against the kept page. Write "on a sample of removed pages".
3. "(...loses its top part) (A goes up to 2^61)": merge the two parentheses.
