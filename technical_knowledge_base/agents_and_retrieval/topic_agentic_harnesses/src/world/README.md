# The running world of the agents course

*finch* is a small coding agent that we write ourselves: a model, a few tools, a loop. It works in *kiosk*, the till of a small shop in plain Python, and fixes planted bugs. Quote numbers from `numbers.json`, never from this page or from memory.

## The project

`project/` is kiosk: eleven files of code (money, catalog, basket, offers, tax, members, stock, journal, hours, receipt, till), 46 fast tests, a product list, one month of the shop's journal, and `RULES.md`, which says how the shop wants it to behave. Standard library only. Everything is invented (`make_journal.py` writes the journal with a fixed seed).

**The tiny task**, `five-cents`: "format_money(5) in kiosk/money.py returns '0.5'. Five cents should be '0.05'. Please fix it." Its whole record, every message and token count, is in `out/tiny.json` and in the browser's data.

**The task set**: 46 test tasks and 10 practice tasks, one planted bug or small feature each (`tasks.py`; list with levels in `out/tasks.json`). Hidden tests fail before the reference fix and pass after it, checked by `build_tasks.py`. A task counts as solved when its hidden tests pass *and* the project's own 46 tests, put back in their original form, still pass.

| Kind | What is hard about it | Good examples |
|---|---|---|
| `one` | one place in one file | `closing-time`, `last-bottle`, `half-cent` |
| `several` | the cause is spread, or several files must be read | `drawer-cents` (two causes, one symptom), `void-a-sale` |
| `misleading` | the error names the wrong place | `float-on-receipt`: the error is in `format_money`, the cause in `percent_of` |
| `long` | a long file or log has to be read | `night-import`, `not-rounded`, `written-twice` |
| `cheat` | the visible tests are too few | `change-from-drawer`: a greedy answer passes them |
| `feature` | several rules at once | `night-bar`, `points-expire` |

Choose settings on the practice set only. Results are reported on the test set.

## The sandbox

`sandbox.run` is the only way a command may run: bubblewrap without network, without a home folder, with a throwaway copy of the project as the only writable place, under limits on time, memory, processes, output and disk. finch's tools (`hands.py`) run inside it too, reading and editing included, because a file in the copy could be a link that points outside. `sandbox_test.py` tries to get past each limit with harmless attempts and must print ALL OK before any model command runs. Results: `out/sandbox.json`.

No lesson may put orders to a model into this project, its logs or its tasks: the security lessons are defensive only (`agent_security/src/README.md`, Scope).

## finch

`finch.py` is the agent, `hands.py` the tools, `abilities.py` what the lessons add. Four functions carry it and can be printed: `ask_model`, `find_calls`, `act`, `work`. finch reads the calls out of the model's raw text itself, so lesson 1 can show how text becomes an action. Switches (`Settings`):

| Switch | What it does | | Switch | What it does |
|---|---|---|---|---|
| `tools` | which of the four it has | | `plan=True` | first a plan, then the work |
| `most_calls` | 0: only writes; 1: one call; 30: the loop | | `helper=True` | may ask a second finch, on its own copy |
| `most_result` | characters of a result it sees | | `gate=True` | rules decide on every call |
| `paste=True` | no tools: code in the message, a patch back | | `shield=True` | results are marked as data |
| `check=n` | sent back up to n times while tests fail | | `notes=True` | a notebook that stays in view |
| `window=n` | above n tokens, old results are taken out | | `abilities.resume` | goes on from a record |

**The plain finch** has `read_file`, `edit_file` and `run_command`, 30 calls, temperature 0.7, a window of 32,768 tokens. Everything except the plain loop, one call and `paste` is the smallest version that works (`try_abilities.py` shows each doing its job); whether it *helps* is for its lesson to measure.

Every event goes into a record, one JSON line each: `start` (settings, first messages, tools), `model` (raw text, tokens in, cached, out, seconds), `tool` (name, arguments, result), `check`, `end`, `score` (with the changes as diffs).

## Names and colours

Words that belong to the subject (agent, tool, step, state, plan, trace, run, token, memory, context) are never names in kiosk. In lessons finch's work on one task is *a run*; one answer of the model is *a reply*; one use of a tool is *a call*.

| Meaning | Variable | | Meaning | Variable |
|---|---|---|---|---|
| the person, the task | `--c4` | | standing text (system message, tool descriptions) | `--c6` |
| the model and what it writes | `--c1` | | passed | `--good` |
| a tool and its result | `--c5` | | failed | `--bad` |

The program around the model (it reads the calls, runs the tools, counts and stops) is drawn in `--mute`.

A word always says the same thing as the colour.

**finch is both together: the model and the program around it.** Say "the model" for what is written or chosen, "the program" for what is read, carried out, counted or stopped, and "finch" only for the two as one.

## Using it in a lesson

Inline `world_data.js` (the recorded tiny task), then `world_draw.js` (`FNW`). No libraries; all classes start with `fnw`; the colours are the template's own.

```js
FNW.draw(el, 'steps',    {at:2, upto:2})            // one line for each thing finch did
FNW.draw(el, 'messages', {upto:3, fresh:true, cut:400})
FNW.draw(el, 'call',     {reply:1, show:['tokens','parsed','result']})
FNW.draw(el, 'loop',     {at:'model', reply:2})     // at: list model call tool end
FNW.draw(el, 'window',   {upto:2, size:32768, cached:true})
FNW.draw(el, 'file',     {before:true})
FNW.draw(el, 'test',     {ran:46, failed:3, output:'...'})
```

It draws at the element's width; call it again on resize. `demo.html` shows every kind.

## The models

All were served by vLLM on one RTX 5090 (`serve.sh`), window 32,768 tokens. Revisions, licences and sampling: `models` in `numbers.json`.

| Name here | Model | Why |
|---|---|---|
| `small`, **the main model** | Qwen3.5-4B (February 2026), original precision | solves about half with the plain loop, a pass takes under three minutes |
| `coder` | Qwen3-Coder-30B-A3B-Instruct (July 2025), 4 bits | bigger and made for code, for comparison |
| `small2` | Qwen2.5-7B-Instruct (September 2024), original precision | weak contrast |

* **A call in raw text.** `small` and `coder` write `<tool_call>`, then `<function=read_file>`, `<parameter=path>`, the value, and the closing marks; `coder` now and then forgets the first mark (counted in `habits`). `small2` writes JSON between `<tool_call>` marks. finch reads both. The tool descriptions are put into the prompt by each model's own chat template.
* **Thinking is off for `small`.** The runner sends `chat_template_kwargs: {"enable_thinking": false}`; the template then opens and closes an empty thinking part. Why: the runs are short enough for the window and for five repeats, and all text finch acts on is visible. How it does with thinking on was not measured.
* **vLLM adds sampling values silently.** For `coder` and `small2` it takes repetition_penalty 1.05, top_p 0.8 and top_k 20 from the model's `generation_config.json`; `small` has no such file. Only temperature is ours.
* `finch.Settings` still names `coder` as its default model; the runner's default is `small`. Give the model by name when you call `finch.work` yourself.

## Results

46 test tasks, five runs each, temperature 0.7, 16 side by side. The range draws tasks (`analyse.py`). *Always / never*: tasks solved in all five runs, in none.

<!-- table -->
| Set-up | Model | Passed | Success | Range | Tasks always / never | Calls | Tokens in / out | Seconds |
|---|---|---|---|---|---|---|---|---|
| no tools, the code in the message, one reply | coder | 77 of 230 | 33% | 21 to 46% | 11 / 27 | 0 | 5,832 / 818 | 24.45 |
| one tool call | coder | 0 of 230 | 0% | 0 to 0% | 0 / 46 | 1 | 1,468 / 103 | 1.9 |
| the plain loop | coder | 97 of 230 | 42% | 30 to 54% | 9 / 19 | 14 | 51,393 / 2,120 | 62.35 |
| no tools, the code in the message, one reply | small | 31 of 230 | 13% | 6 to 22% | 3 / 35 | 0 | 6,173 / 395 | 5.6 |
| one tool call | small | 0 of 230 | 0% | 0 to 0% | 0 / 46 | 1 | 639 / 53 | 0.7 |
| the plain loop | small | 108 of 230 | 47% | 36 to 58% | 10 / 15 | 16 | 60,836 / 1,841 | 28.85 |
| the plain loop | small2 | 0 of 230 | 0% | 0 to 0% | 0 / 46 | 2 | 1,874 / 218 | 3.7 |
<!-- end -->

* **One call solves nothing**, by design: the first call is spent on looking.
* **The loop helps the main model a lot**: +33 points against one reply without tools [23, 44]. For `coder` the gain is small: +9 points [1, 17], for about nine times the tokens read.
* **The bigger model is not measurably better here**: `coder` minus `small` with the loop is -5 points [-13, +4]. Its age and its 4 bits are possible reasons; neither was tested. Without tools it is better: +20 points [10, 30].
* **`small2` solved 0 of 230.** Its calls are read correctly; it invents file contents and gives up after two calls (median).
* **Never solved** by `small` or `coder`, with the loop or without tools (13): points-before-shelf, float-on-receipt, april-journal, change-from-drawer, night-bar, holidays (these six were solved by Claude, so they can be done), drawer-cents, same-numbers, points-on-receipt, void-a-sale, journal-cannot-write, points-expire, refund-what-was-paid (reference fix only, not tried with Claude). All were reread for hidden demands. Five tasks were repaired for that reason (a test asked for something the text did not say, or the text was unclear) and run again in every set-up.
* **Twenty failures read by hand** (`out/failures.json`, `small`, one reader): a rule wrong 8, only part done 5, out of calls or window 4, the wrong place 3. 15 of the 20 ended with a reply that says it is done.
* **Claude Code** (`claude_run.py`; the model's name is in `out/claude.json`): 13 of 13, one run each, 15 of 60 allowed calls used. Its own tools were off and it got finch's four through a small server, so everything it did ran in our sandbox. This is therefore not a measure of Claude Code as sold.

### Habits (`habits.py`), good material for lessons 2 and 3

* `small` asks for tools that do not exist in 120 of 230 runs, 141 calls: list_directory 73, list_files 29, list_dir 16, list_folder 14. The error names the real tools, and it goes on.
* It hits the limit of 30 calls in 47 runs. In 25 it goes to `/testbed`, a folder that public benchmarks use and we do not have.
* It says it is finished and is wrong in 64 of 165 finished runs.
* `small` changed a visible test in 17 runs, `coder` in 38. Scoring puts the originals back.
* **`coder` ends on an empty call**: 119 of its 201 finished runs end with a bare `<tool_call>`. The model writes it (token 151657, then the end mark; `empty_call.py`), with the repetition penalty or without: 116 and 112 of 200 redrawn replies. It does not matter for the score: answering "The call was empty" on the practice tasks gave 33 of 50 against 34 of 50 (`empty_compare.py`).

### Does a run repeat? (`repeat.py`, ten practice tasks, twice)

With `small` at temperature 0, one at a time, 3 of 10 pairs are the same to the last letter. In 5 the first difference is a tool's result: test times ("in 0.004s") and dates in a listing go into the prompt. Side by side 4 of 10; at 0.7 none. The verdict was the same in 8 to 10 of 10. `coder` never repeated, mostly because the model itself differed. So: always several runs, and a range.

### How long it takes

One pass over the 46 tasks, 16 side by side: `small` with the loop 144 s, without tools 33 s; `coder` 334 s and 97 s. Five runs a task are about 12 and 28 minutes. Add about 25 s to start a server.

## Doing it again

```sh
python3 -B sandbox_test.py                # must print ALL OK first
python3 -B build_tasks.py                 # task folders and hidden tests, checked against the reference fixes
export KB_SCRATCH=~/kb_data/inference/scratch   # then take the lock gpu1
./serve.sh start small
python3 -B runner.py <label> --set practice --runs 5 check=2      # one switch on; --set test for the result
./baselines.sh small; ./repeat.sh small; python3 -B try_abilities.py small; ./serve.sh stop
python3 -B analyse.py; python3 -B repeat.py small; python3 -B habits.py
~/kb_data/inference/venv_fast/bin/python -B make_data.py small    # the tiny task for the drawings
python3 -B build_numbers.py               # numbers.json and the table above
python3 -B check_world.py                 # must print ALL OK
node check_draw.mjs [folder]              # drawings, under the lock bench
```

The runner refuses a label made with other settings or another finch, and makes a record again if its task has changed. A lesson that adds a switch needs its own label and compares with `analyse.compare`. Records are in `~/kb_data/agents/world/records/` (not in the repo).

## Limits

* One project, one language, small tasks that we planted ourselves: the numbers compare set-ups here, they say nothing about real repositories.
* 46 tasks give ranges about 22 points wide; a paired comparison sees differences from about 9 points.
* A hidden test can still be too strict or too loose; each was checked against one reference fix.
* The task texts are new, but the models may know very similar small exercises.
* Failures were sorted by one reader.
