# Lesson 18 (Floating point and stable code): the plan

Written 2026-12-22, before any HTML. Course plan: `../../src/course.md` (row 18, the only lesson of Part 6); world: `../../src/world/README.md`. By-hand numbers: the world's `numbers.json` (`float.*`); the rest: `out/numbers.json` (`compute.py`) and `out/build_it.txt` (`build_it.py`); `check_numbers.py` checks the page against them.

## Opening
Part 6 in two sentences. Three scores (1000, 999, 0), word cat: lesson 1's formula gives 0.313, the same formula in code prints nan (cat, dog) or inf (sat). Question: how can correct maths give a wrong number? Slogan, shown at section 5: "Right formula, wrong order."

## Decisions
- One toy format carries the lesson: 3 exponent bits, 2 fraction bits, bias 3, top field for inf and nan, bottom row (field 0) 0, 1/16, 2/16, 3/16. It has subnormals, so "gaps double" starts at 0.5 and the half-gap rule holds from 0.25 (the smallest normal value) to 14: said on the page.
- The toy shows each failure by hand first: 1.25 x 1.25 = 1.5 (rounding), 10 + 10 = inf, 0.25 / 16 = 0 (range), 1.25 x 1.25 - 1.5 = 0 (cancellation), ones stop at 8 and (8 + 1) + 1 against 8 + (1 + 1) (sums), and the part's combined problem is the loss of (3, 2, 0) in the toy.
- Exact in algebra, then what the floats do: the repair is exact for any m; e^-1000 becomes 0 and 1.368 does not notice; bf16 stores 999 as 1000, which no formula repairs.
- (1000, 999, 0) by hand: loss nan, nan, inf; slopes q - y with sat (nan, nan, -1) as in lesson 5. PyTorch's autograd on the naive code gives (nan, nan, nan): said once, in the Advanced tab's hunt (the page's first version called them the same).
- "Two runs differ" needs a changed order. On this CPU each thread count repeats its own sum exactly; the figure in the text compares 1, 2 and 4 threads.
- The library's sums are not explained: no cause was measured. The swallowing is a running total you keep yourself, one word after another.
- 16-bit grown model: the whole model cast on a CPU (`.to(torch.float16)`), torch 2.15.0; not autocast.
- Delta w is the nudge, m the largest score, epsilon (ε) the gap above 1; "fraction bits" (papers: mantissa, significand). delta only in the Advanced tab.
- The condition number of a function: one clause in section 5, the rest in F4.

## Sections: question / instance / formula / wrong idea / figure
1. **Floating-point number**: which numbers can a computer hold? The toy; 2.5 = 1.25 x 2 as 0 100 01. value = (1 + fraction/4) x 2^E. Wrong: the numbers are evenly spaced. Stepper: the line of values.
2. **Number formats**: what do more bits buy? The loss 2.408 in fp32, bf16, fp16. Exponent bits: range; fraction bits: precision. Wrong: bf16 is a worse fp16. Figure: bits to scale and range.
3. **Rounding**: how wrong is one result? 1.25 x 1.25; half a gap; ε; 0.1 + 0.2 per format. Wrong: 0.1 + 0.2 never equals 0.3. Figure: the two neighbours of 0.3 in 64 bits. In ML: lost updates (SmolLM2 83.8%).
4. **Overflow and underflow**: what lies beyond the ends? e^88 and e^89; inf and nan arithmetic; the puzzle's first half. Wrong: 64 bits fix it. Figure: the ceilings on a log scale. In ML: SmolLM2's gradients.
5. **Cancellation**: how can a small answer be all error? 1.0001 - 1; variance -8. Slogan. Wrong: the subtraction is inaccurate. Figure: stepper, the variance both ways.
6. **Long sums**: why does the order change the total? The toy stops at 8; 2,048, 256; held-out losses of the grown model. Wrong: a sum is a sum. Figure: running averages of the losses in three formats.
7. **Log-sum-exp**: the loss without the big number. ln(total) = m + ln(sum of e^(z - m)), derived on (1000, 999, 0), then the yes-or-no loss as the same move on (z, 0). Wrong: a stable softmax, then ln. Stepper: naive and stable side by side.
8. **Nan hunt**: where was it born? Births, spread, five steps. Wrong: the line that prints nan is the guilty one. Stepper: one bad text in a batch of three.
- **Build it**: toy rounding against NumPy and PyTorch; the loss both ways; finfo and nextafter; the grown model in 16 bits; the size of the nudge (figure); rtol and atol. The last two closed? No: the nudge is a promise of lesson 4, the tolerance is a course requirement; both stay open and short.
- Summary, Part 6 recap with one combined problem (closed), interview.

## Promises paid
Lesson 1: the limits near e^709 and e^88 (4), "one more precaution" (7). Lesson 4: the digits lost in the nudge, 32 bits missing by about 1% (Build it), the yes-or-no loss (7). Lesson 5: section 9's overflow (4, 7), the pass mark (Build it).

## Anchors
On Reading sections: rd-ieee (1), rd-soft (7), rd-nan (8), rd-sum (6). Every other rd-* id stands in the Advanced tab with its text. The old sections 1, 5, 7, 10 stand there as rd-f1, rd-f5, rd-f7, rd-f10. Section map: `README.md`.

## Advanced
The page's first version, whole, as F1 to F10 and Deeper, errors fixed, opened by a table of letters. Float explorer tab kept.
