# Lesson 5, When a connection breaks: plan

Question: refused, timed out, reset or hanging: what is the difference? Slogan: silence and "no" are different answers.
Puzzle: four commands, four failures, Ana tries again each time. Forgotten connection: helps. Reset after a purchase: makes it worse (40 credits). Wrong port and silent firewall: change nothing. Solved at the end of section 5 and in the summary.
Two axes carry the lesson: "no" or silence; before or after the opening (only an open connection can have carried the question).

| # | Core idea | Worked instance | Evidence (lesson5/out) |
|---|---|---|---|
| 1 | "No" or silence | the first packets of failures A and B | puzzle |
| 2 | Connection refused | port 8443; a program at 127.0.0.1 against one at 0.0.0.0 | puzzle, refused |
| 3 | Timeout, opening and reading | eight opening messages in 13 s, 11 in 134 s; a mute program; a model that thinks 8 s; one silent address of two (aside) | puzzle, patience, silent, two_addresses |
| 4 | Connection reset | a purchase that breaks off before or after it is written down | puzzle, reset, killed |
| 5 | The forgotten connection | a router memory of 5 s, a pause of 8 s; signs of life every 2 s; a router that is not strict | puzzle, forgotten, loose |
| 6 | The largest packet | a line of 1,300 bytes, with and without the router's report | too_big |
| 7 | The waiting room | 2 seats, 5 callers | full |

After them: the table "which failure is it?" with the live box (seven recordings), the routine of five commands on a case (it hangs only in the office) and on seven broken networks (`routine`), Part 1 looked back on, one combined problem (skippable).
Tempting wrong ideas: a quick error is the worse one; sending worked, so the connection is fine; "Connection timed out" means a firewall; connected means the program is well.
Not here: certificates (7), HTTP errors, proxies' limits, how often to retry (10), numbers against double purchases (11), SSH (20), the map of all failures (22).
Next: lesson 6, how two strangers agree on an encryption key.
