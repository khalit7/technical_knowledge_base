# Lesson 3, Knowledge exams: MMLU and GPQA: plan
Question: what does a multiple-choice exam measure? Slogan: Guessing already scores a quarter. Prerequisites: lessons 0 to 2. Opens part 2.
Puzzle: GPT-4 has 35.7% on GPQA Diamond; how much did it know? Card: row 3 (GPQA Diamond, invented), "two in five".
| section | question | worked instance | tempting wrong idea | closed |
|---|---|---|---|---|
| 1 One question | what is graded? | mmlu-3080 (sulfur), 201 of 300 | a right letter means a reason | |
| 2 Chance level | where does the scale begin? | 20 known + 20 lucky = 40; GPT-4: 10.7 / 75 = 14% | 35.7% = a third known | five options; scores below chance |
| 3 Two readings | how is the pick seen? | written letter and largest probability, two prompts | a detail | why probabilities; how we ran it |
| 4 Options only | was the question needed? | 126 of 300 without questions | 67 - 42 = real knowledge | the lost question |
| 5 Order | does the place matter? | four orders; 50.3% at A, 77.3% at D | four equal means = no problem | |
| 6 Ten options | do more options cure it? | (67.0 - 25) / 75 against (38.3 - 11.1) / 88.9; the stray space | ten options, so 10%, and no hints | test your own exam |
| 7 GPQA | how to write questions that cannot be looked up? | 564, 546, 448, 198; 65%, 34%, 81%, 22% | experts get 65% on Diamond | 91%; our own question |
| 8 198 questions | what are 1.5 points? | 93.6 against 92.1: 3 questions; 3 : 0, 6 : 0, 10 : 4, 20 : 8 against coins | ranking by one or two points (the costly one) | the two calculations |
| 9 Full | what is it still for? | 72 of 364 entries at 90% or more | full = useless | |
| 10 The row | what would a model score that knows nothing? | 82 of 198 = 43 known + 39 lucky; leads of 12 and 6 questions judged as in 8 | a phone knows two in five | GPT-4.1 nano |
Interview questions of the plan: 40% with four options; reading a choice; leaking answers; 93.6 or 92.1; "beats experts"; is MMLU still worth running.
Left to others: what makes a test old and the ceiling (1), the program around the model (2), wrong keys (4), error-bar theory (6 and the evaluation course), contamination tests (evaluation course).
