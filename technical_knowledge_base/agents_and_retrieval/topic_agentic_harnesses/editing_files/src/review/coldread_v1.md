# Cold read, lesson 4 (Editing files), text_v1

Read: summaries l0 to l3, then text_v1.txt. I saw text only, so remarks on figures concern what their text says.

## 0. Opening: "The repair is right, and the file is unchanged"
1. LOST AT: None in the main line. A small bump: "For this try kiosk/money.py was called kiosk/shop.py." No reason is given for the renaming, and the header says line 22 while the later figure says line 17.
2. UNEXPLAINED: "@@ -22,7 +22,7 @@" (promised for section 4, fine); "part 1 of kiosk/shop.py" (what a "part" of a patch is comes only in section 6); the eight idea names (a list, fine).
3. EXPLAIN BACK: The model can only write a text that describes a change; a program carries it out. In a real call the model had the correct new line, but the change was refused, because the header announced 7 old and 7 new lines and only 2 and 2 followed. So the file stayed as it was. The question is how to describe a change so that it arrives and breaks nothing. No quantity or algorithm here. I could write all of it.
4. QUESTIONS: "For this try kiosk/money.py was called kiosk/shop.py": why? "its header says 7 old and 7 new lines, but it has 2 and 2": why should a wrong count matter if the lines are right? (answered in 4)
5. MISCONCEPTION: that finch normally edits with this patch form. Section 3 says its own tool is another one.
6. FOLLOW: 5

## 1. Edit format
1. LOST AT: None.
2. UNEXPLAINED: "sed" gets a clause, enough. "tokenizer" is known to me.
3. EXPLAIN BACK: An edit format is the agreed form in which the model writes a change so that a program can carry it out. It must say where and what. Four forms: whole file (no where), old and new text (the old text is the where), patch (line numbers plus lines), command (start a program such as sed). For the same change they cost 524, 72, 99 and 45 tokens. The cost is the tokens of the whole tool call, counted with the tokenizer of finch's model. I could write all of it.
4. QUESTIONS: "the command 45": then why not always use commands? (partly answered in the aside of 5) "There are four common ways": can a tool offer several at once?
5. MISCONCEPTION: the cheapest form here (command) is the cheapest in general.
6. FOLLOW: 5

## 2. Whole file
1. LOST AT: None that stops me. First hesitation, main line: "Nothing has to be found, so nothing can fail to fit", and then "A form that can never be refused also can never warn". The table of section 5 says "1 of 486" whole-file calls were refused, so I go back and doubt this sentence.
2. UNEXPLAINED: "made of kiosk's own modules" (how the 536-line file was put together); "A2 in Advanced" (a pointer).
3. EXPLAIN BACK: The model writes the full new text and the program replaces the old file. Cost: the tokens of the reply, the middle one of 20 replies per length; it grows with the file, 523 to 5,227 tokens for 45 to 536 lines, against at most 196 for old and new text. That is also time, 51 seconds against 2. The model writes anew and does not copy, so it can leave lines out; in 3 of 80 replies a large part was lost, and the program still answered "Wrote". It is right for new files and fine for very short ones. I could write all of it.
4. QUESTIONS: "The program's answer was the same as always": why does the program not compare the lengths and warn? (named only in the closing table) "With old and new text it wrote 196": why 72 for the shortest file and about 192 for the others, if the change is the same? "In 3 of these 80 replies": would a larger model lose lines too?
5. MISCONCEPTION: the model copies the file and changes one character; or that losing lines happens only with very long files (the page does not say in which lengths the three cases fell, apart from one).
6. FOLLOW: 5

## 3. Exact replacement
1. LOST AT: None.
2. UNEXPLAINED: nothing important. "path" and "disk" are known.
3. EXPLAIN BACK: The model gives path, old text and new text. Loop: (1) the model writes the call; (2) the program reads the file from the disk now; (3) it counts the old text, character by character; (4) if the count is not 1 it changes nothing and says what it found; the model writes a new call and we go to 2; (5) if it is 1 it replaces, writes the file and answers that it changed. Stored: only the text of the file during the call; the count is computed fresh each time and discarded. Two matches are refused because the program cannot know which is meant; the way out is to copy one more line. I could write all of it.
4. QUESTIONS: "finch has none; its model can use a command for that": why leave out replace_all? "It counts the old text": does the program also check that the model read the file? (answered in 9) What if the new text is wrong but the old one fits? (left to 8 and lesson 5)
5. MISCONCEPTION: a refused edit means that the repair was wrong; or that "exactly once" is about running the call once.
6. FOLLOW: 5

## 4. Patch
1. LOST AT: None fully. Hesitation, main line: "In 29 the numbers were right but the lines around the change were not those of the file: mostly one empty line, where the file has two." I can follow it, but I see no example. In the aside: "10 of 80 fit then, because most have wrong lines around the change, too" needs rereading.
2. UNEXPLAINED: "git apply" (a clause); "git apply --recount" (aside, by context only); "agent Codex", "agent aider" (names, by context); "Claude Haiku 4.5", "Claude Sonnet 5.5" (which is the larger is not said); "an older test of ours with 13 edits".
3. EXPLAIN BACK: A patch lists the lines that go and come, a few lines around them and line numbers. The header is computed so: old count = lines with a space plus lines with "-"; new count = lines with a space plus lines with "+"; each with its starting line. A strict program checks the counts and that the staying and going lines stand in the file, then writes. The model must write the counts before the lines, so it often gets them wrong: 47 of 80 wrong counts, 29 wrong surrounding lines, 1 other tool, 3 accepted. Formats without numbers exist. I could write all of it.
4. QUESTIONS: "the model also had to write 80 changes as a patch": would finch do better with the format without numbers? It was not tried, or the page does not say. "OpenAI's own patch format ... has no line numbers": then how does it differ from old and new text? "it has no way to go back": could the model think first and then write the header?
5. MISCONCEPTION: patches fail only because of the numbers. With the counts ignored only 10 of 80 fit, but that stands in a closed aside.
6. FOLLOW: 4

## 5. The four compared
1. LOST AT: main line, "'Tokens a change': the middle value of the calls that changed a file." In the patch row, are these the 58 patches or also the 351 commands? Do the tokens of the 741 refused calls count? As it stands the patch looks like the cheapest form (154), which nothing in the text corrects.
2. UNEXPLAINED: "1 of 486" refusals for the whole file, after "can never be refused"; "a range from just below 0 to 15" (no number); "it subtracts task by task" (figure note, only named).
3. EXPLAIN BACK: finch worked with each form on 46 tasks, five times each, 230 tries per form, always with commands available too. Solved: whole file 119, commands 108, old and new text 103, patch 79. Points are the difference in tries divided by 230; the range says where the difference would lie 95 times of 100 if other tasks were drawn, and if it contains 0 we cannot tell. The patch is worse; the other three cannot be told apart, and a second round confirms both. Among the forms that arrive, file length decides. I could not write from the page how the range is computed (lesson 0 has it in a clause), nor exactly what "tokens a change" counts.
4. QUESTIONS: "Only 58 changes came in as a patch; 351 it made with commands": then does the table compare forms, or mostly commands? How many changes in the other set-ups were commands? "It does not reach 0, so this is more than luck": but the aside in section 8 shows a range that does not reach 0 and is luck; which holds? "The whole file solved 7 points more": why then does finch use old and new text?
5. MISCONCEPTION: whole file is the best form (119 is the top of the table), or patch is the cheapest.
6. FOLLOW: 3

## 6. Refusal
1. LOST AT: None fully. Hesitation, main line: "With the count: also 1 of 80. In both cases the model mostly did the sensible thing and read the file again." So what is counted is only the very next reply; a reply that reads the file counts as "not in". I had to work that out.
2. UNEXPLAINED: "the record" (known from lesson 3 only loosely); "from err / from None" (Python, known).
3. EXPLAIN BACK: Refusal means nothing of the change is carried out and an error text goes back. All or nothing: check every part first, write only if all fit. A good refusal says what did not fit with the count, that nothing was changed, and what helps next, such as the most similar lines. Measured: 16 refused calls, five replies for each answer, 80 per answer; the share of next replies whose change went in was 1, 1 and 26 of 80. How the program finds "the lines most like the old text" I could not write from the page.
4. QUESTIONS: "finch gives answer 2": why, if answer 3 is so much better? "the lines of the file that are most like the old text": how are they found? "26 of 80": did more tasks get solved, or only a round trip saved? (Lesson 3 found that helpful errors gave no sure gain.)
5. MISCONCEPTION: with answers 1 and 2 the model fails 79 of 80 times. In fact it mostly reads again first.
6. FOLLOW: 4

## 7. Forgiving matching
1. LOST AT: main line, "All three would have done damage: one file could no longer be read, and in the other two, four lines would have moved out of their loop. The shop would then be open on Saturdays only (A3 in Advanced)." Which code, which loop, why Saturdays? It rests on the hours call of section 6 and is not worked out. Also "Of 32 calls refused" does not match the 16 of section 6, and no source is given for the others.
   Smaller, before it: "In Python the spaces decide which lines belong to the if." The two lines quoted in the text show no "if"; I need the figure.
2. UNEXPLAINED: "32 calls refused"; "Saturdays only"; "GNU patch" (a clause, enough); in the aside "its current position", "typographic marks", "commit af101c2".
3. EXPLAIN BACK: If the exact text is not found, the program takes something nearly the same. It saves refusals: GNU patch took 48 of 79 patches instead of 3, and 42 repaired the bug, but 6 said "succeeded" with the bug still there. A matcher that ignores spaces at both ends can move a Python line out of its if: the coffee loses its discount, and all 46 tests pass. So forgive only what cannot change the meaning, never a second match, and say what was changed. The matching as steps I can write only roughly (exact; then without end spaces; refuse if two fit); the stages of a real matcher are in the aside.
4. QUESTIONS: "in 42 of these files the bug was gone": is 42 against 3 not a good bargain? The page does not weigh it. "Forgive what cannot change the meaning, such as spaces at the end of a line": does finch do this? "A matcher that ignores the spaces at both ends": could the program put the right spaces back instead? (only in the aside, aider)
5. MISCONCEPTION: forgiving is always wrong; or that the 6 bad patches were all the program's fault.
6. FOLLOW: 3

## 8. Syntax check
1. LOST AT: None in the main line that stops me. In the source note: "300 tasks of SWE-bench Lite" is unexplained.
2. UNEXPLAINED: "SWE-bench Lite"; "cannot use assignment expressions with comparison" (Python's own message, harmless); "The research agent SWE-agent" (by context).
3. EXPLAIN BACK: Right after an edit the program lets Python's reader go through the file without running it (ast.parse) and adds the file, line and error to its answer. It comes at once, while a test run after five edits does not say which edit it was. For finch: 399 of 920 solved with it, 409 without; 1 point less, range 3 less to 1 more, so we cannot tell; files broke in only 35 of 920 tries. The broken file can be kept or the edit undone. It says that the file is a program, not that it is the right one. I could write all of it.
4. QUESTIONS: "We cannot tell": should I build it in, then? No plain recommendation at this point (it is in the tool of section 9). "Python's own reader is one call": what about other languages? "Two equal set-ups came out this far apart by chance": then is the 10 points of the patch safe?
5. MISCONCEPTION: the check runs the code or tests it; or it refuses the edit like the exact match does.
6. FOLLOW: 4

## 9. Read before edit
1. LOST AT: None. Small stumble, main line: "Here are the three checks of this lesson in one function." In the code I count four tests: seen at all, changed since, exactly once, syntax. The page never lists the three.
2. UNEXPLAINED: "if reading it would need no permission" (source note: permission of whom?).
3. EXPLAIN BACK: A file may be changed only if the model has seen it and it is still as seen. Steps: (1) reading stores the text under the path in seen; (2) at an edit, no entry: refuse; (3) read the file now; different from seen: refuse; (4) count old; not 1: refuse; (5) replace, write, store the new text in seen; (6) for .py files, parse; on an error say so but keep the change; (7) answer. The text just read, the count and the parse result are discarded; seen is kept. I could write all of it.
4. QUESTIONS: "it keeps the text that it last showed to the model": what if the model read only part of the file, or its view was cut (lesson 3)? "a command rewrote it": the model's own sed also triggers the refusal; is that wanted? Does finch have this rule, and did it help? No measurement, unlike every other section, and the page does not say so.
5. MISCONCEPTION: the model must read again after each of its own edits (the box answers it, if opened).
6. FOLLOW: 4

## 10. Summary, table, what is still missing
1. LOST AT: None.
2. UNEXPLAINED: nothing new.
3. EXPLAIN BACK: The model describes the change by the text that stands there; the program carries it out if it fits exactly once and the file is unchanged since seen, then checks that it can be read. The table says which check notices which fault; a shortened whole file and a well-made wrong change are noticed by none. Start with exact replacement plus whole file for new files. I could write all of it.
4. QUESTIONS: "compare the lengths": why is this easy check not in the lesson's tool? "the 24 lines of section 9": they have no way to create a new file; where does that go?
5. MISCONCEPTION: an edit that passed all checks is correct (the page fights this well).
6. FOLLOW: 5

# End

Three places most likely to make a newcomer give up:
1. Section 7, the paragraph "Our runs hold real cases. Of 32 calls refused ...": 32 against 16, a loop that is not shown, "open on Saturdays only".
2. Section 5, table and paragraphs together: four forms, three columns, several ranges, a second round, and a "tokens a change" column whose meaning is unclear (the patch looks cheapest). "1 of 486" contradicts "can never be refused".
3. Section 4, from "In the runs with the longer and longer files": 80, 3, 47, 29, 3, then 4 and 11 of 13, and in the aside 10 of 80, without one example of wrong surrounding lines.

The single change that would help most: in section 7, replace the "32 calls" paragraph by one of its cases worked out on the four lines already shown in the figure of section 6 (file with 8 spaces, copy with 4, what a loose matcher writes, why only one day is left), or move it whole to Advanced, and say where the 32 come from.

Next in value: say what "tokens a change" counts in section 5 and explain the one refused whole-file call; say in section 6 why finch keeps answer 2 although answer 3 did better.
