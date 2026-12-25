# Lesson 3: plan, written before the first run (2026-12-25)
Model: Qwen3.5-4B ("small"), thinking off, temperature 0.7, revision and server as in the world. finch's code from the world, unchanged; only the tools differ (tools3.py). One change at a time against the plain finch (read_file, edit_file, run_command).
Known before (from the world's 230 records of the plain finch, read for this plan): 141 calls to tools that do not exist, nearly all for a list of files; 178 calls for a file that does not exist; 12 runs with a full window, most after reading data/journal.log.
## Set-ups
- list_a: plus list_files, no arguments, gives every file with its number of lines.
- list_b: plus list_directory, one optional argument path: the name the model asks for most.
- shell: only run_command.
- part: read_file gives at most 100 numbered lines, says which lines of how many, and how to get the next ones (optional argument first_line).
- terse: every error of the program or a tool becomes the one word "Error". What a command prints is not touched.
- helpful: errors say what to do next (the files there are, the tool to use, the closest lines).
- bare: tools and arguments keep their names, all descriptions are taken out.
- full: three to four sentences for each tool.
## Runs
- Practice: all eight and the plain finch, 10 tasks, five runs each. Compared with the plain finch, run here on the same tasks (the world has only three runs of each).
- Test: 46 tasks, five runs each (runs 1 to 5), FOUR set-ups: the better of list_a and list_b; shell; part; and one of terse, helpful, bare, full.
- Rules, applied by the script: of list_a and list_b the one with fewer calls that end in an error of the program or tool (tie: more solved). Of the last four the one whose number of solved practice tries is furthest from plain (tie: the larger relative change of the tokens read in all).
- Control: the plain finch once more on the test tasks (runs 6 to 10). It shows how far two equal finches lie apart.
## Counted
Solved (hidden tests and the project's own), against the world's loop_small, 108 of 230. Also: tokens read and written, calls and seconds of the middle try; tokens read in all; calls to tools that do not exist; calls for files that do not exist; refused edits; full windows; use of the new tool.
Range: tasks drawn with their five runs, 10,000 times, middle 95 percent, both set-ups on the same draw (as analyse.py). A range that contains 0: cannot tell.
Expected: small or no differences in solved tasks. That is reported as it comes out. Anything else found by looking is called that.
Apart from that: tokens of each tool's description, counted by the server.
2026-12-25 16:54:55 decided BEFORE any test run of plain, part, full was seen: main comparison = plain runs 6 to 10 of this batch (made in the same holds as part and full); the course's own runs (108) and both together are shown beside it; a difference under about 10 points = cannot tell, whatever the range says.
