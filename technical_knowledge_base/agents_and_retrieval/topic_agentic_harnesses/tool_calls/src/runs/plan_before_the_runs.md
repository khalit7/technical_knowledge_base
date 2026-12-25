# Lesson 1: plan, written before the runs (2026-12-25)
Model: Qwen3.5-4B ("small"), thinking off, temperature 0.7, seed = run number. Prompts are settled on the 10 practice tasks; results are the 46 test tasks, five runs each (230 replies). Range: tasks drawn with replacement, each with its five runs, 10,000 times, middle 95 percent; two set-ups compared on the same drawn tasks.
## A, B, C: only the FIRST reply to a task, one thing on offer: reading a file
- words: the system text says in plain words that it can read a file by asking for it.
- form: the system text asks for one line, CALL {"name": ..., "arguments": {...}}.
- trained: the tool is described through the model's own chat template.
Counted by one fixed program for each set-up: (1) no call found; (2) a call found that cannot be read; (3) wrong name; (4) wrong arguments; (5) good: can be carried out as it stands; apart from that: does the file exist; is there text after the call. For words there is no agreed form, so the shapes of the requests are counted instead, by fixed patterns.
Also words, read by the most forgiving rule we can think of (the first file name in the reply): how often does it name a file of the project at all, how often more than one.
## D: the same as trained, but nobody stops at the end mark (ignore_eos, at most 700 tokens)
Counted among replies with a call: does the text after the call hold an invented result; is the invented result the true text of the file; how many further calls; does it claim to be done. With the stop: the same counts on "trained".
## E: finch's plain loop, own five runs (seeds 6 to 10) over the test tasks, world code unchanged
Counted: replies, calls, calls per reply, calls without a readable form, wrong name, wrong arguments; after an error for a wrong name: is the next call one to a tool that exists. Success is NOT a result of this lesson (the world owns it).
## F: single demonstrations, one each, labelled as such
The round trip printed on the page (temperature 0), the same call through the server's own reading (tool_choice auto).
## Settled on the practice tasks (before any test run)
- words: the first wording. No wording gave anything a fixed rule could read, so the choice does not matter for the count.
- form: four wordings gave a good first call in 16, 16, 14 (form, form2, form3) and 19 (result) of 50 first replies. The best, "result", goes to the test.
- trained: the first wording (50 of 50; the other 49 of 50).
- nostop: continues trained. Added after looking at the practice replies: "rawfree", one running text without any chat marks in the wording of "result", because after its end mark this model mostly invents a message of the person and seldom a result; counted: does it write RESULT itself.
- E runs with the loop as it is in the world.
## G: third version, planned after the reviews and before its run (2026-12-25)
Question: is it the trained form, or the makers' longer instructions that came with it? Set-up "long": our CALL line, described with the makers' instructions rewritten line by line for it (same rules, same order, same example with two values, the same description of read_file, the same place in front of our own text). No tools go to the server. Written once, not tuned; the ten practice tasks are run only to see that the program reads the replies. Then 46 test tasks x 5, counted by the same fixed program as "form". Reported whatever comes out: usable calls with range; differences trained minus long and long minus form, on the same drawn tasks.
Reading: long near trained means the instructions made the gain; long near form means the form did; between, both.
