# Expert check of the final polish, lesson 7

## Errors

None.

## Doubtful but defensible (optional, one clause each)

1. **Section 6, 420 against 440.** The text explains the last 20 (440 at 50 s, 460 at 51 s), not the first 20. In the samples, arrivals from 30 to 50 s ran at 25.6 to 26.1 a second, not 25. Fix: "about 440 at 50 s (arrivals ran a little above 25)".
2. **Section 6, interview box.** The trim dropped the diagnosis when throughput falls; the main text keeps it. Fix: after "arrivals against throughput" add "(if it fell, look for dead workers, then a slow dependency)".
3. **Section 5, table caption.** "Counted in neither column" is unclear: the table has three. Fix: "counted neither as calls nor as dead".
4. **Closing paragraph.** The trim removed the only motivation for "sagas", still in lesson 8's title. Fix: restore "and some changes span services that share no database".

## Checked and correct

- **Section 2:** every run with workers calls the app, except `onetx` (section 4) and `reuse` (Advanced A1, which says so).
- **Section 3:** lease 3 s in the code; 164 - 112 = 52. In the logs, a free worker sometimes took an older job first, so the new wording is right.
- **Section 4, runs:** crashes 124, 109, 98, plus 16 each from the killer jobs; 1,000 credits and replies, 3 of 3; dead after 8 claims, 6 of 6; pauses 35, 36, 39, 0 extra; id-only ack 32, 35, 33 extra.
- **Section 4, stuck key:** app kill 3 of 3. By the retry code each 409 counts and the 8th attempt goes dead, no refund; "not run" is right.
- **Section 4, transaction (read, not run):** a crash before BEGIN writes nothing; inside, all three writes roll back and the lease returns the job; after COMMIT the job is done. A late worker matches no row. Separate writes, ack first: job lost, as stated.
- **Section 5:** 1,000, 1,185 and 1,011 calls; 11.4 s against 9.6 s; at most four calls at once; the time-limit sentence agrees with the aside and summary.
- **Section 6:** 15.2, 456, 21, 420, 460, 49, 9.7, 13.9, 18.4, 13.2, 115 and 4.3 (measured 4.27 to 4.31).
- **Summary:** INSERT median 1.177 ms. Other trims change no meaning.

Not run: Docker, SQL, a browser.
