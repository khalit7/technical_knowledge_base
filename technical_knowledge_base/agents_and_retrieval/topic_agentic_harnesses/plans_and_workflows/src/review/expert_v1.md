# Lesson 8, expert review 1

## Errors
1. S2: "In four of them kiosk/catalog.py was not among the files asked for in step 1 ... In the fifth try the file was open." It was open in none of the five. In seed 22 the model asked for it in step 2 and got "there is no tool 'read_file'".
2. S5 and summary: "a wrong step costs twice, once when it is followed and once when it is only checked." See (3).
3. S8: "no file on the list is forgotten." See (5). "Nobody leaves them" holds only for the outer steps.
4. S3: "the list is that rule: go one step further down only when the shape above has failed." Not Anthropic's: its patterns "aren't prescriptive" and suit kinds of task.
5. S4: "although it was told to begin with one." See (4).
6. S6 and summary: "a model that loses its way." The paper shows only stopping early.
7. Production stack tab: Claude Code's token names "priced at $0" is out of date since 2.1.331 (from decisions.md; not rechecked).

## The five questions
(1) I rebuilt all 230 loop tries up to the first reply with an accepted change and ran the hidden tests (scripts: expert_l8/). Of the 108 solved, 71 were already right; 37 only after a later change (in 29 a command ran in between). Sentence: "The loop wins in two ways: its first change is right more often (71 tries against 44), after more looking and trying; and 37 more tries became right only through a later change, for which the path has no step." Found by looking, no test of causes.

(2) 2609.20804v1 (17 Sep 2026), 128k window, SWE-bench Verified, one run each. It supports "it helped the one model that often stopped early" (30B: 13.6 to 25.2%; runs without an edit 68.6 to 27.8%). For the other three no difference was shown, which is not "changes little"; their price went up once and down twice. No contradiction with ours: both our rows are "cannot tell", and size is not strength (our 30B solves 38%, the 4B 47%). Possible reason, untested: our 4B seldom stops early (14 of 230 without a change).

(3) Ten tasks, 100 tries each; tries (solved):

| | changed the file the wrong plan names | only others | nothing | all |
|---|---|---|---|---|
| wrong plan | 54 (5) | 13 (7) | 33 (0) | 100 (12) |
| no plan | 19 (7) | 71 (40) | 10 (0) | 100 (47) |

Sentence: "With the wrong plan, 87 of 100 tries changed the wrong file or nothing; the 13 others did about as well as without a plan." (The other two tasks: 13 and 15 solved.)

(4) No: "before you change anything", and nothing was changed.

(5) At once, up to 16 by default. A list of answers comes back, with null where an agent failed or was stopped. filter(Boolean) removes these, so a file can vanish silently: compare the lengths or name the missing files.

## Doubtful
- S2 does not say that 108 is the top of 88 to 108. Even against 88 the path is 19 points behind; 91 lies inside.
- Larger model: the late rule stands only in a closed box; add a clause beside the numbers. Its range (+1 to +14) excludes 0: say why it is still "cannot tell". Its path ran 230 tries (52 solved); say so.
- Right plan: "helps" in the main line, "may be small" (1 to 40) in the box; four of twelve tasks got worse.
- Agentless makes 40 candidate patches and selects one; our path makes one. "Models have become better at choosing since" has no source.

## Correct
Main table and tokens; path then loop 84; plans 87/62/25, handwritten, and the page says the right one holds the answer; larger model 52/63/35; 86, 39, 53 of 103, 170 of 186. Definitions, the paper's table, Agentless, ReWOO, plan mode and to-do defaults match their sources. Terms and the 9 points agree with lessons 0, 2, 3, 6; 1, 4, 5, 10, 13, 14 only word-searched. Old page: no figure lost; 38 text lines reworded or cut, only some opened.
