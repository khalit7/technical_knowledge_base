# Lesson 4, DNS: plan

Question: who knows the address behind a name? Slogan: an answer lives until its time runs out.
Puzzle: the service moved 20 seconds ago; Ben reaches it, Ana's program calls the old place. Solved in section 4, avoided in section 5.
Running instance: `chat.test`, 60 s, asked at 0, 20, 45 and 65 s, moved at 25 s.

| # | Core idea | Worked instance | Evidence (lesson4/out) |
|---|---|---|---|
| 1 | The name | 5,000 programs or 1 entry; three addresses, 60 answers | kinds |
| 2 | The DNS question and its answer | two packets; dig line by line | walk |
| 3 | The source | 80 + 3 x 20 ms; a second name needs 2 questions | walk |
| 4 | The time to live | the puzzle by hand; table of three values; live box | puzzle, live |
| 5 | The planned move | three moves at second 42 | moves |
| 6 | The remembered "no" | a typing mistake twice; a name asked for too early | no |
| 7 | Kinds of entries | five kinds, one use each | kinds |
| 8 | The look-up on your computer | hosts file; silent against broken first resolver; a kept connection | computer, kept |
| 9 | Three answers compared | four faults made on purpose | routine |

Tempting wrong ideas: packets carry the name; my computer asks the root; changes spread through the internet; an alias sends the browser elsewhere; emptying my computer's memory is enough.
Not here: Kubernetes names, signed entries, cloud resolvers, attacks (Advanced); proof of who answers (7); what refused and silent mean (5).
Next: lesson 5, when a connection breaks.
