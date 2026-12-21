# Lesson 8: expert review, final polish (CPU only)

## Errors

1. **Section 4, "with a prompt in nearly every step" (256) and "one in four" (64).**
   - users / 256 is prompts per step on average, not the share of steps carrying one.
   - The runs show prompts bunched into a few long steps:
     - 64 users: p90 gap 8.6 / 8.4 ms (fp8 / 4-bit), p99 75 / 131. Under 1 step in 10 carries prompts.
     - 256 users: median 18.8 / 24.3, p90 98 / 155, mean 36.9 / 54.4. About 23% of steps are long.
   - The model stands: the mean step is linear, and bunching is why the median gap is decode-only even at 256.
   - Fix: "on average, bunched into a minority of long steps". Drop "nearly every step".
2. **"fp8 leads because its prompts cost 2.66 times less" states the roof ratio as fact.**
   - Implied cost of one prompt = (users / measured tokens/s - median gap) / (users / 256).
   - 16 bits: 31.2 / 31.8 ms (bf16, 16 / 64 users), 31.3 / 32.0 (4-bit), within 5% of the modelled 30.3.
   - fp8: 18.0 / 17.6 against 11.4 modelled, so the ratio is about 1.8. Same order.
   - Say "2.66 times at the roof, about 1.8 as the runs imply".

## Doubtful but defensible

- The 16-bit predictions also run high at 256 (4,590 against 4,128; 4,694 against 4,197); the text names only fp8's.
- Section 5, "costs nothing measurable" (9.52 against 9.53 ms): a one-user, short-context test cannot show a cost at 4,096 tokens, but the text says so.
- The Marlin line matches srv_l8_awq.log line 41; only padding and prefix differ.

## Checked and correct

- Section 4: decode-only medians, 2.0 prompt tokens per answer token, 30.3 and 11.4 ms per prompt, and all nine predictions reproduce exactly. The order matches at every load; the 4-bit lead at 64 is 27% predicted, 26% measured.
- Section 5: running median 62 against 50 in all three repeats; TPOT 67.5 to 75.7 ms; 1.11 times the tokens.
- Section 1 aside: 8 values per power of two, error at most 1/16, smallest normal 2^-6; 152,064 = 151,665 + 399.
- Section 3: 544 KB at least, about 1 MB measured.
- e4m3: 400 to 432 gives 416, ties to even.
- Section 6: parentheses merged. Nothing else new is wrong.
