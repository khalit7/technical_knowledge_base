# Tool calls: source

`bash build.sh` writes `../index.html` from `parts/` and `build_lesson.py`, which fills the `@@slots@@` from `runs/*.json`, `run/` and `reading_time.json`. Kind: **lesson** (lesson 1 of the agents course). Plan: `lesson_plan.md`; terms: `terms.json`; visuals: `viz_ideas.md`.

- **Reading**: `20_read_a` (start, 1, 2), `b` (3, 4), `c` (5 to 7), `d` (8, 9, summary). Ids and classes `tc-*`; figures `51_js_tc_figs.js`.
- **Advanced**: `30_tab_adv_a` (A1 to A5, ours); `31_tab_adv_old`, `04_tc_adv_css`, `60` to `64` (A6 to A9): sections 1 to 4 of `building_a_harness`, taken over whole with their players, figures and recordings. Only references to other pages and sections were reworded. The harness code they name stays in that page's `src/harness/`.
- **Printed and run**: `run/tools.json`, `run/one_call.py` (port 8017, the world's server; run once on a second server, port 8018, output in `runs/one_call_out.txt`).
- **Runs** (`runs/`): Qwen3.5-4B, revision 851bf6e8, vLLM 0.35.0, one RTX 5090. `first.py` (first replies in each set-up, temperature 0.7, seeds 1 to 5), `count.py` (`out_practice.json`, `out_test.json`), `loop.py` (finch's plain loop, seeds 6 to 10), `loop_count.py` (`out_loop.json`), `roundtrip.py`, `api.py`, `examples.py` (replies quoted). They ran in a scratch folder, where the full records are; paths inside point there. The plan written before the runs: `runs/plan_before_the_runs.md`.
- **Checks**: `check_numbers.py`, `check_page.mjs <shots folder>`.

## Things to know about the numbers
- "In the right form" is about form (readable, a real tool, the right argument), not about whether the file is the right one.
- The makers' form (called `trained` in the scripts) and its longer instructions were first measured together; the set-up `long` separates them.
- The 30-call limit of finch cut 55 of the 230 whole runs; their last call was written and not carried out.
- The world's own runs (seeds 1 to 5) give the same picture: 3,957 calls, 141 wrong names, 9 wrong arguments.
- Seldom seen here: the model inventing a *result* after its trained end mark (12 of 229). It mostly invents the person. The page says so.

## Built as lesson 1 (2026-12-25)
- **Ledger**: 107 units of the older sections 1 to 4: core 69, depth 26, fat 12; all others found on this page.
- **Left for other lessons**: the Loop lab's step 1b (lesson 2), the front page's section on tools (lesson 3), typed agent libraries section 1 (lesson 17), other coding harnesses section 1 (last page).
- **Length**: `reading_time.json`.

## Review

### 2026-12-25, round 1 (cold read, checker, expert; copies in `review/`)
- **A new run, `long`** (`first.py`, planned before it ran, `plan_before_the_runs.md` G): our CALL line with the makers' instructions rewritten for it. 146 of 230 calls in the right form, against 119 (brief) and 229 (makers' form). Makers' form minus long: 36 points (29 to 43); long minus brief: 12 (0 to 23, reaches 0). So the page now says that the form itself matters for this model; that longer instructions help is not shown. Served on another card of the same type.
- **"The form it was trained on"** is now "the form that its makers supply": no statement of Qwen's makers was found. Training stands in the closed box as the likely reason, with OpenAI's statement about its own models.
- **Expert's errors**: 1 the limit is 30 calls (checked in every record's settings); 2 "in the right form", 220 of 229 name a file that exists; 3 of the 12 opened results eight are a bare mark, two fragments, two have content (all read again); 4 `tool_choice: "none"` explained below the program and in A5; 5 "after the last call"; 6 the program answers all calls of a reply and stops at a cut one; 7 "the others you will meet most"; 8 the sentence is gone.
- **Expert's doubts**: Anthropic's one user message is in section 9's table; 481 is the file, 489 the file with the marks around it (recounted with the tokenizer), one clause in section 6; the figure in section 4 names what is left out; asynchronous tools in A5; the 24 results of the running text: a few give no file text (A3).
- **Section 4** has one idea and one count (24 of 230 running texts). The run without a stop is in a closed box with its own count; 201 and 179 only in A3.
- **Section 8**: finch's instructions are quoted. 133 of the 230 first replies hold several calls and 29 of the 3,776 later ones, so the two counts of the first draft did not clash; the cause was not tested, and the box says so.
- **Section 2**: our form's description is shown; the range follows the table; plain words are no longer a bar beside the calls. **Section 3** announces the changed question and names who applies the template. **Section 5**: the fourth question is answered by trying; the table went to A4. **Section 7**: `read_file` opens the file when it is called, and `FILES` holds the names it may open (`.py` and `.md`); shorter output. **Section 9** says what was switched, and that the order still matters with this model's template (rendered with swapped ids: they are ignored).
- **Menu**: the second half of section 7 keeps 7 lit. **Chart**: ranges are bars with their numbers.
- **Answered, not changed**: how bad a second model reading plain words would be, and whether swapped results mislead the model, were not measured; what a full window means is lesson 6, results that carry orders lesson 11.

### 2026-12-25, round 2 (every section 4 or 5; copies in `review/`, `*_v2.md`)
- **Section 4**: the running text is described in plain words. It was not a server that never stops: without a stop text it went on until the model ended by itself (61 of 230) or had written 700 tokens (169). The rule now covers an invented result between two calls: after the first call only further calls count; at any other text the reply is cut and the rest dropped, also from the list. finch (unchanged) relies on the end mark: nothing stood between or after the calls in its 4,006 replies with a call.
- **The printed program** does this in `read_reply`, and sends an error back when the marks of a call are there but no whole call can be read. `run/test_one_call.py <kiosk folder>` tests it against a stub, 22 cases: one and two calls, an invented result between or after calls, each missing tag, a damaged first or second call, a cut reply, an unknown tool, wrong arguments, a missing file, a path outside, no call. Run again with the model; output in `runs/one_call_out.txt`.
- **Section 5**: a damaged call is not an ordinary answer. **Section 7**: the two patterns walked through; why the calls are read here and not by the server. **Section 9**: `auto` in a clause; the reason for "before any text". **Sections 1 and 2**: the thinking part in a clause, the makers' instructions announced, "only the form is counted" at the first number.
- **Numbers corrected**: A4, one of the 4,006 replies with a call was damaged (refund-doubles, run 7, cut by the length limit); A2, 9 replies, not 7, try another shape (six like code or a command, two bare JSON, one tag of its own). Section 8: "often", not "very often" (98 of 230).
- **Reading time**: 25 min (24.98 at 230 words a minute); it was 24 before this round.
