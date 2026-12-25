# Lesson 6: plan, written before the runs (2026-12-25)
Model: Qwen3.5-4B ("small"), thinking off, temperature 0.7, finch unchanged (src/world). Range: tasks drawn with replacement, each with its five tries, 10,000 times, middle 95 percent; two set-ups are compared on the same drawn tasks (the world's analyse.py). A range that contains 0: we cannot tell. Solved: the world's rule.
Seen before this plan: the world's loop records (parts of the window, cached tokens, the 12 tries that ended with a full window).

## From the records, no runs
The parts of the window at each reply; tokens read against number of replies; how much of it came from the cache; the 12 full windows; what fills the window (results, the model's own text, standing text).

## Run 1: the front changes, or it does not (replay)
The 46 recorded tries of the world's loop, run 1 of each task. Every request of a try is sent again, word for word, one at a time, with room for one token of reply: so only reading is timed. Three versions, their order drawn at random for each try, each with a cache of its own (cache_salt), empty at the start of each try:
- fixed: as recorded.
- front: one line with the time stands first in the standing text and is new at each request.
- end: the same line stands at the end of each new result and stays there unchanged.
Counted: tokens read, tokens from the cache, seconds until the reply, for the middle try and for all. The five-cents task and one long try also with the whole reply written (as many tokens as recorded), for the time of a whole try.

## Run 2: how much of a result the model gets to see
most_result = 500 and 2,000 characters (finch's own switch: the beginning of the result, then "[cut here: N more characters]"), 46 test tasks, five tries each, seeds 1 to 5, 16 side by side. Compared with 20,000 characters, the world's loop records of the same day, same code, same seeds. Practice tasks: only to see that it works (one pass each), nothing is chosen.
Main counts: solved; tokens read; calls; endings. Reported whatever they are.

## Run 3: the same tasks with a lot of text that has nothing to do with them
The standing text is followed by about 12,000 tokens of other Python code (files of Python's own library), named as files of another project that are not needed. The server gets a window larger by exactly the length of that text, so that the room for work is the same as before. Compared with a run without the text on the same server: no, with the world's loop records (same model, same seeds), because the plain finch never needs more than 32,768.
Main counts: solved, calls, endings. One amount, one kind of text, one model: it can show harm here, it cannot show that there is none elsewhere.

## Added after the first results of run 2 (2026-12-25, 16:30)
With 2,000 characters the model asked for exactly the same thing again after 625 of 1,289 cut results, and tokens read did not fall. So one more set-up, written down before it ran: 2,000 characters and a note that says how to get the rest ("This was up to line 61. To read on, call run_command with: sed -n '61,101p' kiosk/journal.py"; for commands: add tail, grep or sed). Practice tasks once to see that the note is right, then 46 test tasks, five tries each. Compared with 2,000 without the note, and with 20,000.

Corrected later (25 December, after the expert review): the count of 625 took a read followed by an edit of the same file for "the same". With the tool's name compared it is 595 of 1,289.
