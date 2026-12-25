# Cold read, lesson 4 "Editing files", text_v2

Read from the text only, so remarks on figures are about the words and numbers in them, not their look.

## 0. Opening (The repair is right, and the file is unchanged; The change is right, and it was refused)
1. LOST AT: None in the main line. The figure cannot be understood yet ("its header says 7 old and 7 new lines, but it has 2 and 2"), but the caption says so and names section 4.
2. UNEXPLAINED: "@@ -22,7 +22,7 @@" and "header" (announced for section 4); "breaks nothing on the way" (only clear after section 2).
3. EXPLAIN BACK: The model knew the right repair for the five cents, but the file was not changed. The model can only write a text that describes a change; a program carries it out. Here the description contradicted itself: its header announced 7 lines and it had 2. So the question is how a change must be written down so that it arrives and does no harm. Nothing here I could not write.
4. QUESTIONS: "It has read the file, and it knows the repair": why did the program not just do it, when the intention is obvious? (answered in 4 and 7). "The model asks for a tool": is changing a file one tool, or can it also be done with a command? (answered in 1 and 5).
5. MISCONCEPTION: that this patch form is the one finch normally uses. Nothing here says that it was a test of another form; one learns that only in section 3 ("This is finch's own tool, edit_file").
6. FOLLOW: 5

## 1. Edit format
1. LOST AT: None.
2. UNEXPLAINED: "tokenizer" (figure caption; I know it as an ML engineer). Tokens are explained.
3. EXPLAIN BACK: An edit format is the agreed form in which the model writes a change so that a program can carry it out. It must say where, and what shall stand there. Four forms: the whole file (no "where"), old and new text (the old text is the "where"), a patch (line numbers and signs), a command (a program such as sed does it). For the same one-character repair they take 524, 72, 99 and 45 tokens of the whole tool call. All four gave the same file. I could write all of it.
4. QUESTIONS: "the command 45": then why not always use commands? (answered in the aside of section 5, only there). "You start a program and hope that it finds the place": what does the model learn if it does not? (same aside).
5. MISCONCEPTION: that the shortest form is the best one, or that these four costs hold for any change.
6. FOLLOW: 5

## 2. Whole file
1. LOST AT: None.
2. UNEXPLAINED: "(A2 in Advanced)" is a pointer only. "For the longest file it wrote 5,227 tokens": that this is the middle one of 20 replies stands only under the figure.
3. EXPLAIN BACK: The model writes the complete new text and the program puts it in place of the old. Nothing has to be found, so it always goes in. It costs as many tokens as the file is long: 5,227 against 196 for 536 lines, 51 seconds against 2. It can also lose text silently: in 3 of 80 replies a large part was missing, once 492 of 536 lines, and the program still said "Wrote". It is right for new files and acceptable for very short ones. I could write all of it.
4. QUESTIONS: "What always fits can never warn": could the program not compare the number of lines and warn? (only answered in the summary table). "In 3 of these 80 replies it left out a large part": does that happen with large models too, or only with this small one? (open). "With old and new text it wrote 196, and no more than that for any other length": why 72 for the shortest file and about 195 for the rest? (open; I guess more surrounding text is needed when the line stands in the file more than once, but the page does not say it).
5. MISCONCEPTION: that the model copies the old file and only changes one place. The page fights this directly. A second one: "very long file" as the only danger; the page does not say at which lengths the 3 losses happened (one was at 536).
6. FOLLOW: 5

## 3. Exact replacement
1. LOST AT: None.
2. UNEXPLAINED: Nothing that blocks. "edit_file" is introduced here.
3. EXPLAIN BACK: The model writes a path, the old text and the new text.
   1. The program reads the file from the disk at that moment.
   2. It counts how often the old text occurs, character by character.
   3. If the count is not 1, it changes nothing and answers with what it found; the model reads this and writes a new call.
   4. If the count is 1, it replaces the old text, writes the file and says so.
   Nothing is stored between calls in this version; the count is made anew each time. Two finds are refused because the program cannot know which is meant and would otherwise change the wrong function silently. The way out is to copy one more line. I could write all of it.
4. QUESTIONS: "copy one more line": what if a whole block occurs twice? (follows, but not said). "finch has none; its model can use a command for that": why does finch lack such a useful switch? (open). "The program reads the file from the disk, as it is at this moment": and if it changed since the model read it? (section 9).
5. MISCONCEPTION: that "exactly" refers to meaning, so that one space cannot matter; or that a found old text proves that the change is right.
6. FOLLOW: 5

## 4. Patch
1. LOST AT: None in the prose. In the figure "A line too few": "the patch says / return f"{sign}{euros}.{rest:02d}"" beside "the file has / return f"{sign}{euros}.{rest}"". The first row also differs, and nothing says that this is the "+" line and not the slip. I had to work out that the intended slip is the missing empty line below. Slight stop.
2. UNEXPLAINED: "git apply" (known from git; named in the aside); "(A4 in Advanced)"; "larger models did better, though not all of them well" has no number here.
3. EXPLAIN BACK: A patch lists lines that go ("-"), lines that come ("+") and lines that stay (a space), under a header with the starting line and the number of lines, old and new. How the numbers are made: old count = lines that stay plus "-" lines; new count = lines that stay plus "+" lines. The strict program checks the counts, then that the old lines stand in the file, looking near the given number if that is a little off. Of 80 patches it accepted 3; 47 had wrong counts, 29 had right counts but lines that were not in the file, 1 was no patch. The cause of the wrong counts was not tested: the header comes before the lines, or it is a habit of writing 7. Formats without numbers exist, and then the place is found by the lines. I could write all of it, except how far "near" is.
4. QUESTIONS: "If a line number is a little off, ours looks near it": how near, and what if it finds two places? (open). "The program then finds the place by the lines alone, much as in section 3": would our model do well with such a form? It was not tested, or the page does not say. "With the counts ignored 10 of the 80 fit" (aside): so the counts are not the main trouble? That weakens the main line's "Mostly the numbers of the header were wrong", and a reader who skips the aside will not learn it.
5. MISCONCEPTION: that counting is the only problem, so that dropping the numbers cures patches for this model. The aside corrects it (10 of 80), the main line and the summary ("Our model mostly got the numbers wrong") do not.
6. FOLLOW: 4

## 5. The four compared
1. LOST AT: "Their results lie at most 7 points apart, and lesson 3 showed that finch differs by up to 9 points" (main line). The table is in tries of 230. I must turn tries into percentage points myself (16 of 230 = 7 points). The help, "9 points, about 20 tries", stands only under the figure. A short stop, not a wall.
2. UNEXPLAINED: "points" here (see above). "a second round (section 8)": that this round had the syntax check switched on is not said here, so a pure repetition is assumed.
3. EXPLAIN BACK: Each form was finch's tool for changes on 46 tasks, five times each; commands were always possible too. Solved: 119, 103, 79, 108. Tokens for a change = all tokens written in calls that should change something, refused ones included, divided by the changes that went in: 745, 376, 1,083, 523. 741 of 799 patches were refused, so the model mostly used commands. The patch is probably worse; among the other three one cannot tell. The form decides whether a change arrives and its price, not whether it is good; finch uses old and new text. I could write all of it.
4. QUESTIONS: "The patch is probably worse": the difference is 24 tries, hardly more than 20; why "probably" here and "cannot tell" there? (only in the statistics aside at the end). "it made 351 of its 404 changes with commands": then 53 were patches, but 799 minus 741 is 58; where are the other 5? (open). "commands only 108": if commands do as well, why have an edit tool at all? (the aside gives half: sed is silent; the main line does not answer).
5. MISCONCEPTION: that the whole file is the best form because it has the highest number; the page corrects it. Or that the 79 measures patches, although most of its changes were commands.
6. FOLLOW: 4

## 6. Refusal
1. LOST AT: None that stops. "How often did that reply bring a change that went in?" followed by "1 of 80 each. That is no failure" needs a second reading: first it looks like a bad result, then one learns that the model read the file first.
2. UNEXPLAINED: "written from err where the file has from None" is Python (known). "calls refused 17 of 567" in section 5 against "16 calls were refused because the old text did not fit" here: the one other refusal is not explained.
3. EXPLAIN BACK: When a change does not fit, the program changes nothing at all, also when a patch has several parts, because a half-changed file is a state nobody has in mind. The answer should say what did not fit with the count, that nothing was changed, and what helps next. The test: 16 refused calls, three possible answers, five next replies each = 80 per answer. Measured: replies among the 80 that brought a change that went in. Bare error 1, count 1, with the lines of the file 26. So the lines save a reply; whether more is solved was not measured, and finch keeps the count. I could write it, but not how the program finds "the lines most like the old text".
4. QUESTIONS: "What helps next: the lines of the file that are most like the old text": how are they found? (open; needed to build it). "'0 times' and '2 times' need opposite repairs": yet the answer with the count did no better than the bare error; does the count help at all? (open; all 16 cases seem to be of the kind "0 times"). "26 of 80": and the other 54, did they read again or fail again? (open).
5. MISCONCEPTION: that 1 of 80 means that finch's own answer nearly never leads to a repair.
6. FOLLOW: 4

## 7. Forgiving matching
1. LOST AT: None in the main line, but the densest place: "A loop goes through the two parts, and inside it, indented by 8 spaces, stand the four lines that write down the days." One must read the code on the right to follow the damage. In the figure the new text also has new lines ("if end == start: day = start else: ...") which nobody mentions; I wondered for a while whether these did the harm.
   In the aside "Who is strict, and who forgives?": "it takes the first match from its current position on": what position? Not explained.
2. UNEXPLAINED: "3 fail instead of 1": why one test fails before (presumably the bug of the task) is not said. "without spaces at both ends", "current position" (aside). "all 46 tests that kiosk brings along" is a different 46 from the "46 test tasks" of section 5; not pointed out.
3. EXPLAIN BACK: If the old text is not found exactly, a forgiving program takes something nearly the same, for example ignoring spaces at line ends. This helps: GNU patch took 48 of 79 patches instead of 3, and 42 of these files were repaired. But an edit may go in and be wrong: four lines with 4 instead of 8 spaces were put behind the loop, so only the last part, Saturday, counted. Python did not complain. The rule: forgive only what cannot change the meaning, never a second match, and say what was changed. finch forgives nothing. I could write it; not how the "several stages from strict to loose" work in general (only the aside lists them).
4. QUESTIONS: "It took 48 of the 79 patches instead of 3, and in 42 of these files the bug was gone": that is a large gain, so why is strict still better? The stated reason is that a refusal costs one reply and a wrong edit anything; how frequent wrong edits are stands in the aside. "in four of them the patch held no repair at all": and the other two? (open). "Forgive what cannot change the meaning, such as spaces at the end of a line": can that not matter inside a string? (open).
5. MISCONCEPTION: that forgiving is always wrong, or that all products that forgive cause this damage. The aside (aider moves the new text too, and repairs this very call) corrects it; the main line does not mention it.
6. FOLLOW: 4

## 8. Syntax check
1. LOST AT: None.
2. UNEXPLAINED: "GPT-4 Turbo" (known as a model). "920" = four forms times 230, left to the reader. "Python's own reader" is what I know as the parser; fine.
3. EXPLAIN BACK: Right after a change the program lets Python read the file without running it (ast.parse) and adds the error to its answer. This catches an edit that fitted but left no valid program, at once and with file and line, whereas tests show it later. For finch: 399 of 920 solved with the check, 409 without, so one cannot tell; only 35 of 920 tries had such a break. The broken file is kept, so that a change may take two edits; SWE-agent undoes it. The check says that it is still a program, not that it is the right one. I could write all of it.
4. QUESTIONS: "The research agent SWE-agent throws such an edit away": which of the two is better? (open; reasons for both are given). "mostly through commands": does the check also look after commands? "right after a change" suggests it, but how the program notices a change made by a command is not said. "18.0% solved with the check, 15.0% without it": is that more than chance? We were just taught to ask that; the page only says that it is the authors' number.
5. MISCONCEPTION: that a file that passes is correct. Fought directly.
6. FOLLOW: 5

## 9. Read before edit
1. LOST AT: "with tempfile.NamedTemporaryFile(dir=place.parent, delete=False) as f:" (main line, the code). The paragraph below explains why there is a second file, so I can go on, but at the moment of reading several lines (copymode, resolve, encode before writing) have to be guessed. "shutil.copymode" is never explained.
2. UNEXPLAINED: "shutil.copymode(place, f.name)", ".resolve()"; "ValueError" in check 4. "that needs a sandbox" was defined in lesson 0.
3. EXPLAIN BACK: A file may be changed only after the model has seen it and only while it is still as seen. Stored: for each path the text last shown to the model (seen). Steps of edit_file:
   1. Path not in seen: refuse.
   2. Read the file now; different from seen: refuse.
   3. Give old and new the line endings of the file; count old; not 1: refuse.
   4. Replace; turn into bytes (refuse if impossible); write to a second file, which takes the place of the old one in one step.
   5. Set seen to the new text (the earlier text is discarded).
   6. For .py: can Python read it? If not, say so, but keep the change.
   Six calls show each check once. finch itself has only the third check, and the use of the others was not measured. I could write all of it.
4. QUESTIONS: "It keeps the text that it last showed to the model": and if a command of the model itself, for example sed, changed the file? By the code the next edit is refused; not said. "finch's own tool has only check 3, and we did not measure what the others would bring": why recommend four checks when finch does without? (partly open; the reason is only the possible harm). "It never saw the file. With exact replacement a guessed old text mostly ends in a refusal": is check 1 needed at all for exact replacement? (half answered). What if the model read only a part of a long file, as in lesson 3? (open).
5. MISCONCEPTION: that finch works with this tool; the sentence that it has only check 3 comes late. Or that check 2 makes changes by others impossible to lose: between check and saving there is still a moment (the page does not claim otherwise and does not mention it).
6. FOLLOW: 4

## 10. Summary for later (with In use, What is still missing, asides)
1. LOST AT: None in the main line. In the aside on statistics: "with the lines 31 more than with either other answer (14 to 51), drawing the 16 refusals": "drawing" as resampling has to be guessed from the sentence above.
2. UNEXPLAINED: Nothing new. "A1 in Advanced" is a pointer.
3. EXPLAIN BACK: The model describes, the program carries out and checks. Name the place by its text, say only what changes; do it only if it fits once and the file is unchanged; then see whether it can be read. The table says which check notices which damage; a shortened whole file and a well-made wrong change are noticed by none. Begin with exact replacement, plus the whole file for new files. I could write all of it.
4. QUESTIONS: "none of these. Do not use the form for long files, or compare the lengths": why does the tool then not do that? (open). "The edit fitted, the file can be read, and the model says 'done'": how is a wrong change found? (lesson 5).
5. MISCONCEPTION: "How does a model change code without breaking it?" is answered with "It describes the change", which can sound as if the four checks keep code from breaking. The next table and "What is still missing" correct it.
6. FOLLOW: 5

# End
The three places most likely to make a newcomer give up (none is a wall):
1. Section 9, the 37 lines of code: the four checks are easy, but they are mixed with line endings, bytes, a temporary file and copymode, which are explained only afterwards or not at all.
2. Section 7, the damage by four spaces: prose, two versions of the code and the opening hours must be held together, and the new text also has extra lines that nobody mentions.
3. Section 5 with the results of section 6: many counts in different units (tries, points, calls, tokens for a change; 230, 404, 799, 80), and the step from tries to points is left to the reader.

The single change that would help most: in section 9, show first the short core with only the four checks (about 15 lines), and then the full tool with the safe saving and the line endings, each extra line with its reason beside it. Small and cheap besides: write "16 tries, 7 points" in section 5; mark the "+" line in the figure "A line too few"; say in section 7 that the added "if end == start" lines are the model's repair and not the harm; bring "with the counts ignored only 10 of 80 fit" into the main line of section 4.
