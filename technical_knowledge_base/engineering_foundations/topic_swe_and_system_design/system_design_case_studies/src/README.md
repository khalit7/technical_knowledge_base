# System design case studies: source

`bash build.sh` writes `../index.html` from `parts/` (its first lines say what goes where). Links: `{{text|url}}`, `n:<id>` for Notion, `#t-<tab>` for a tab.

## 2026-12-22: Rebuilt as lesson 14 of the SWE and system design course
**Question:** how do you design a system you have never built, out loud, in an hour? **Motto:** estimate first, then draw only the boxes the numbers ask for. Plan: `lesson_plan.md`.

**What changed.** The Reading tab was seven designs in one template. It is now one lesson: the method, one design worked through and built (a link shortener on FastAPI and Postgres, put under load), three short designs that are hard for other reasons (rate limiter, news feed, booking a seat), and the hour. The seven designs went whole into the Advanced tab, one closed block each, with their estimates, 3D build-ups, sources and quotes.

**Reading time** (`html_utils/audit_pages.mjs`, 230 words a minute): before: Reading 41 min plus 28 closed, Design drill 1, Further reading 3. After (round 2): Reading 29 min plus 8 closed, Advanced 77 (closed blocks), Design drill 1, Further reading 3. The main line is shorter because it teaches one method on four small designs; nothing was dropped, the seven large designs moved to Advanced.

**Where each old section is now**

| Old section | Now |
|---|---|
| The idea in one screen (hero, terms, the seven designs in one table) | Advanced A2; its core idea is the lesson's section 1 |
| The method, out loud; the estimating toolkit | Advanced A2; the method itself sections 1 and 8, estimating section 2 |
| Design 1, URL shortener | Advanced A3 (Bitly's size); our own size, built and measured: sections 2 to 4 |
| Design 2, Rate limiter | Advanced A4; the race on a real Redis: section 5 |
| Design 3, Chat | Advanced A5 |
| Design 4, News feed | Advanced A6; the decision: section 6 |
| Design 5, LLM gateway | Advanced A7 |
| Design 6, RAG service | Advanced A8 |
| Design 7, Job scheduler | Advanced A9 |
| How to practise, the traps | Advanced A11; short form section 8 |
| Glossary | Advanced A12; the lesson's own terms in a table in its summary |
| Design drill | its own tab, as before; its links open the Advanced blocks |

The old anchors are kept (`#s-url`, `#s-rl`, `#s-chat`, `#s-feed`, `#s-gw`, `#s-rag`, `#s-job`, `#s-method`, `#s-one`, `#s-prac`, `#s-gl`). The pages that link here link to the page, not to an anchor. New in Advanced: A1 (the runs) and A10 (file upload with a CDN, a payment).

**Runs.** `lab/l14_runs.py` (the course's world plus `lab/l14.yaml`, `l14_links.sql`, `l14_links.py`, `l14_k6.js`) writes `runs/l14_*.json`; `lab/l14_data.py` turns them into the tokens of the text and `parts/22_js_l14_data.js`; `lab/l14_numbers.py` stops the build on a number without an origin and on any changed sentence that holds a number (`--accept` after reading). PostgreSQL 17.6, Redis 7.4.6, no GPU used. The older blocks keep their two laptop runs (`lab/measure_pg.py`, PostgreSQL 16.2, 2026-10-04), labelled as such.

**Corrected.** Lambda H100 price $4.59 (was $3.99), with its date and source; the feed's 375,000 deliveries a second is our product, Twitter's own figure is 347,000; Claude Sonnet price read again on 2026-12-22; the feed's "34 times" was one laptop's setup and is no longer called the lesson.

**Checks.** `check_figs.mjs [dir]` (the lesson's figures at three widths), `check_page.mjs [dir]` (every control of the Advanced designs and the drill), `check_stages.mjs [dir]` (the seven 3D stages), `lab/l14_numbers.py`, `terms.json` with `html_utils/term_order.py`, and `recompute.py` (the older estimates; run by hand).

**Ledger:** 571 units: core 51, depth 490, fat 30; problems 0. The five new fat units are tab names, the old section navigation and three further-reading cards.

## Round 1 of the review (2026-12-22)
Newcomer's scores: opening 5, sections 1 to 8: 5, 4, 4, 3, 4, 4, 4, 5, summary 5. An expert found 6 errors.
- **The design meets its own requirements.** Section 2 now asks for a count that the team reads from the table (no owner, no page), and for links that work when a machine dies; section 4 answers that under "Step 5 again: what breaks next?" (a spare copy, two replicas as in lesson 9) and adds the worst minute at 20 times the size. The replicas and the load at 20 times are reasoned and computed, not run.
- **Section 4's code** is a shorter loop; the clean stop is an aside and writes once more after the loop (a stop during a write lost clicks before). The speed of the hot row and the few per cent answered in time are worked out from the same run.
- **Runs repeated with the new code** (`links`, `max`, `crash`, `seats`, `feed`; new: `row`): version 3 with a warm cache; a stop during a write; seats spread out inside a transaction; the feed's query takes at most 50 posts of each author, with 100,000 and 1 million posts. `limiter` was not repeated.
- **The disk's speed changes from run to run**: one row took about 290 to 350 changes a second in a run that morning and 530 to 660 in the published one. The page compares numbers only within one repeat.
- **Sections 5 to 8:** the limit holds only while the counter exists; the 75 is derived, so no second check; the reason why Twitter stopped its service is called a guess; the failing seat versions ran without the key; the clock has a closing step; the puzzle's nine boxes are named and judged.

## Round 2 of the review (2026-12-22)
Every section at 4 or 5, except the second half of section 4 (3). No new runs.
- **Section 4** finishes the hot row first (readers and the writer; more connections; a second pool). The cache's numbers went to Advanced A1 ("no clear gain": the repeats overlap), the load at twenty times to an aside; "Step 5 again" keeps only the dying machine, with its price.
- **Corrected:** a queue would have saved the redirects, only the count would run about two minutes late; the slow feed query at 1 million posts is another plan, not a cost that grows with history; the disk also varies between repeats (`runs/l14_links_earlier.json`, an earlier run of the same day with the same code, before `in_1s_by_second` and `one_change_ms` were recorded).
- **Clauses:** `fetchval`, the pool and `BaseModel` before the code; what Redis is and why `INCR` is atomic; when counting in memory is right; fewer numbers in section 6; what the ID service and the analytics store are.

## Round 3 of the review (2026-12-22)
Section 4 at 3, every other section at 4 or 5. No new runs.
- **Section 4** in three parts under the method's own step names (step 5, step 6, step 5 again). The reason for the 3% follows the test, with its sum; the result table went into sentences (every repeat is in A1); the two safety arguments are an aside.
- `21_js_rd_common.js` differs from the template in one line: a step list may be a block that holds several `ol.sx` (section 4's steps run across two sub-headings).
- **Corrected:** the 68,000 waiting clicks hold only if the workers commit click by click; the cache was a little ahead on one link; our own 0.9 TB does not fit in memory either; replicas may not show a brand-new link yet, so the primary answers while it lives.

## Final polish (2026-12-22)
Every section at 4 or 5. Two sentences corrected (the percentages are from one repeat; why a million people would give fewer feeds a second), who takes over when the primary dies, section 1's worked pair, links to lessons 11 to 13 under their new titles and sections. In A3's stage the label "90% of redirects answered here" appears later, so that it no longer crosses "ID range service" while the camera moves. `l14_links.py` got one comment after the runs (the function that holds the clean stop); no statement changed.

# Before the rebuild (the seven designs, now in Advanced)

File names below are the old ones: `20_read_a.html` is now `30_tab_adv_b.html` (its styles: `02_old_css.html`), `20_read_b` to `20_read_h` are `30_tab_adv_c` to `30_tab_adv_i`, and `20_read_i` is `30_tab_adv_k`.

`sh build.sh` writes `../index.html` from `parts/` (same build as the parent root: `{{text|url}}` links, `n:<id>` for Notion, `#t-<tab>` for tabs).

- Reading: `parts/20_read_a.html` (styles, the idea in one screen: core sentence, hero, you need, new terms, the one-screen table; the method out loud; estimating toolkit) to `20_read_h.html` (one file per design: b URL shortener, c rate limiter, d chat, e feed, f LLM gateway, g RAG, h job scheduler), `20_read_i.html` (how to practise, traps, glossary in a closed block; closes the tab). Each design: framing, requirements, live estimate, what the numbers say, the 3D build-up with its step list, the decisions that matter (core); API and data model, further deep dives, real companies, failure modes and interviewer notes (closed blocks).
- CSS: `02_split.html` (explainer-page template, unchanged; `build.sh` cats it after `01_head.html`); page additions (`.sc-pin`, `.sc-leg`, step tags) at the end of `20_read_a.html`'s style block.
- JS: `21_js_rd_common.js` (the explainer-page skill template, unchanged), `21_js_rd_fmt.js` (adds `RD.fmt`, which the template lacks), `23_js_est_data.js` (generated), `24_js_est.js` (live estimate tables evaluating the same formula strings as Python), `25_js_s3.js` (3D renderer v2, template, unchanged), `26_js_designs.js` (the seven build-up specs: lanes, parts, edges, the bottleneck at each step, counters; estimate mounting; measured-result rendering), `27_js_hero.js` (the hero), `31_js_drill.js` (Design drill), `33_js_sc_arch.js` (the shared 3D architecture stage, `window.ARCH`), `34_js_sc_designs.js` (each design's kinds of parts, camera and layer of numbers), `99_js_tabs.js` (skill template, storage key `sdcs-tab`).
- Estimates: `est_spec.json` holds every input (sourced or labelled illustrative) and every row as an expression. `python3 recompute.py` evaluates them, asserts the shared constants equal the root's `src/num/num_data.json`, runs 25 checks against published figures and arithmetic, writes `recompute_out.json` and `parts/23_js_est_data.js`.
- Measurement: `lab/measure_pg.py` (PostgreSQL 16.2 from the pgserver wheel, psycopg; about 2 minutes) -> `inputs/pg_measured.json`. Run from a scratch directory: `uv run --no-project --python 3.12 --with pgserver --with 'psycopg[binary]' python lab/measure_pg.py out.json`. Redis was not installed, so the rate-limiter race was measured on PostgreSQL (the page says so).
- Research: `inputs/research_a.json` (shortener, rate limiter), `research_b.json` (chat, feed), `research_c.json` (gateway, RAG, scheduler, notifications): verbatim quotes with URL, date and status, fetched 2026-10-04; `inputs/bitly_headers.txt` (a live `curl -I`).
- Checks: from the repo root, `node <this folder>/check_stages.mjs [shots dir]` (the 2026-11-07 section below) and `node <this folder>/check_page.mjs [shots dir]`, which clicks every stage step, every estimate button and an edited input, every drill prompt and reveal, at 390 dark and 920 light, fails on errors, NaN, undefined or sideways scroll (with reduced motion) and compares `EST.evaluate` with `EST_EXPECT` (recompute.py) for every row.
- Shape: Part B of the topic method, departing where the content is a set of cases rather than one mechanism: the Reading tab is one template repeated seven times, so each design is self-contained; the standalone visual is a practice tool (the drill) rather than a lab, because the page's job is applying the siblings' techniques, which already have their labs.

## 2026-11-07: split layout, seven 3D build-ups, explained and autoplaying (the 2026-11-06 rollout)
- **Templates** `02_split.html`, `25_js_s3.js` (renderer v2), `21_js_rd_common.js` and `99_js_tabs.js` (key `sdcs-tab`) copied unchanged. `22_js_dia.js` (the 2D build-up renderer) was removed: its seven diagrams are now 3D stages.
- **One shared architecture stage** (`33_js_sc_arch.js`) draws any design from its spec in `26_js_designs.js`: lanes as faint floor strips, clients as phones, a load balancer as a low slab, services as blocks, fleets as three blocks, caches as upright glass plates, queues as a rail of slabs, stores as stacks, shards as three small stacks; requests flow as dots along every edge; the bottleneck of a step turns red (its incoming flows too) and the camera moves in close to it; what a fix adds turns green. Under 520 px the camera looks along the lanes, every step about some parts moves in close to them, and only those parts are named. The counters (naive value struck through) sit under the stage in a sticky block with it at 1100 px and wider.
- **Each design's own layer** (`34_js_sc_designs.js`), every number from `EST_EXPECT`, `EST.defaults` or `MEAS`: shortener, the 6- and 7-character code spaces as glass plates filled 63% and 1%, the cache's 90%, 18 TB; rate limiter, 100 a second at each gateway adding to 5,000, then the measured race (117, 118, 119 against a glass plate at 100) and the atomic fix (100, 100, 100); chat, the 2,000,000 polls, then fan-out (one message through its gateway to the channel server, one copy to each gateway holding members, then to the phones), 657 TB, 333,333 heartbeats; news feed, fan-out on read (one read flowing to 12 boxes that stand for the 75 followed accounts), fan-out on write (one post into 20 follower timelines), the celebrity (48 boxes standing for 31 million followers, 93 million inserts), the hybrid (the celebrity's post stored once and merged at read), 2.88 TB of RAM, inactive users dropped (share drawn illustrative, said on the stage); gateway, the one bill and the vendor outage; RAG, 35 million chunks and 215 GB, 8 chunks a second; scheduler, the double run and the top-of-hour burst as 60 bars, one per second (125,000 in second 0, then about 2,083 a second).
- **Step lists**: the old per-step captions (script-written) became `ol.sx` lists in the HTML, one item per step (65 items), titled naive, bottleneck or fix; no caption repeats them. The "Try" paragraph and the legend became one line under the counters.
- **Splits**: the idea (text left, hero right), every design's requirements and "what the numbers say" (left) beside its live estimate (right), every build-up (stage right, step list left), the rate-limiter race (text left, measured bars right), the feed measurement and the celebrity decision (left) beside the measured bars (right). Full width: the one-screen table, the method and toolkit, the decisions that have no visual, every closed block, How to practise, the Design drill (a reader-driven tool), Further reading.
- **Kept 2D, and why**: the hero (a time budget and a grouping of constraints, read at once flat), the estimate tables (numbers in rows), the two measured bar charts (values on a linear axis), the method table.
- **Checks**: `node <this folder>/check_stages.mjs [shots dir]` from the repo root: at 1400 light, 920 light and 390 dark every stage plays when scrolled into view, steps to its last step with one list item per step (and one spec step), stops redrawing off screen and never moves under reduced motion; splits are two columns at 1400 only; at 1400 px no two stage labels overlap at any step, settled or 0.7 s into the transition (`ARCH.overlaps`); every number in the step lists and on the stages is checked against `EST_EXPECT`, `EST.defaults` and `MEAS`. `check_page.mjs`'s never-autoplay assertion moved there, inverted.
- **Ledger** (problems 0): 571 units: core 347, depth 199, fat 25. 7 added for the step lists (now static text).
- **Length**: Reading core 32.4 to 41.4 min (7,453 to 9,511 words), closed 27.8 unchanged, Design drill 1.0 and Further reading 3.3 unchanged. The growth is the 65 step-list items, which are the old diagram captions moved into the page text (the audit did not count script-written captions); nothing was added to the prose and nothing knowledge-bearing was cut. Read without the step lists, the core is the same 32 minutes.

## The 2026-10-24 rebuild to the teaching contract
- **Top:** the core idea in one sentence (every design is the same seven steps; what differs is which number binds), a new static hero (`27_js_hero.js`: the steps to scale with the drill clock's minutes, and the binding number of each design grouped by constraint kind), "You need" (the root's Step 6 and Numbers, and the five sibling owners of the building blocks), five new terms; the one-screen table kept as the index. The old "what every design has in common" box and the reading-time note were cut (the hero and header carry them).
- **Each design keeps its core inline:** requirements, the live estimate, what the numbers say, the step diagram, and the decisions that matter, condensed to the choice and its reason. API and data model, the secondary deep dives (301 against 302, cache-aside, when to split; limiter placement and hot keys; ranking; the vector index; time zones), every "what real companies built" block with its quotes, the failure tables and "what interviewers listen for" moved into closed blocks, verbatim. Long quotes in core (Stripe's fail-open rule, the INCR leak warning, Google cron's reasoning) moved next to their source in the closed blocks, the claim staying in core.
- **Visuals:** hero added; the feed measurement is now bars (before/after on the same graph, each pair on its own linear scale) with the table closed; the seven step diagrams stay inline and no longer start playing on first scroll (skill `RD.anim`).
- **Glossary** moved into a closed block: every term is defined at first use, and the hero's "New terms" lists only this page's own.
- **Kept as a tab:** the Design drill, a practice tool across all designs (the page owns the interview method), not the explanation of one mechanism.
- **Ownership:** building blocks stay linked, not taught: partitioning and leases (distributed systems fundamentals), delivery semantics (queues), retries, breakers and limiter algorithms (reliability), Little's law and caching (capacity planning), the gateway's mechanisms (gateways and routing), retrieval and its evaluation (the RAG topic and RAG evaluation).

## Length judgement
| | Before (audit 2026-10-23) | After (2026-10-24) |
|---|---|---|
| Reading, core (230 words a minute, `html_utils/audit_pages.mjs`) | 59.2 min | 32.4 min |
| Reading, closed details | 3.6 min | 27.8 min |
| Design drill, Further reading | 1.0, 3.2 min | 1.0, 3.2 min |
| Visuals drawn in Reading | 7 | 9 |

Why 32 minutes is right: the page owns the act of combining the siblings' building blocks, which can only be shown on whole designs, and seven designs each cost about 3.5 core minutes (requirements, estimate, interpretation, a stepper, the decisions); about a third of those words are the estimate tables, requirements boxes and diagram captions that the method itself consists of. No case was cut: each exercises a different binding constraint (storage, connections, coordination, fan-out, money, memory, a burst), which the hero makes visible; cutting one would remove that constraint from the page. Everything a first read does not need (APIs, schemas, sources quoted at length, failure tables, rehearsal checklists) is closed and optional.

## Knowledge ledger (`ledger.json`; `python3 html_utils/ledger.py check`: problems 0)
564 units: core 340, depth 199, fat 25. 546 were drafted by `ledger.py init`; 18 were added by hand for script-rendered visuals (hero, estimate tables, the seven diagrams, the measured bars, the drill), each keyed to a caption or heading. Keys were first assigned by matching each sentence's longest surviving run of words, then checked by hand; fat units carry a `note` (wind-ups, headings, the reading-time note, the old "in common" box restated by the hero).
