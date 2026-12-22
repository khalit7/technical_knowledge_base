# Topic pipeline: building a root and its children with a team of subagents

Purpose: the end-to-end sequence the lead session follows for a new topic (or a full rebuild of an existing one) built by subagents, plus the rules that kept ten topics safe, cheap and correct, and a short path for a single page.

The lead plans, briefs, verifies, commits, publishes and keeps the log. Agents research, run, build and check one unit of work each (one tab of the root, or one child page).

## 0. Before anything: is this a team job?
- A root with labs and several children: yes, follow this file.
- One child page, one paper, one tech-news issue, one rebuild: see "Single page" at the end.
- A batch of papers: one agent per paper with [briefs/paper-agent.md](briefs/paper-agent.md), about four at a time (end of this file).
- A batch of articles: one agent per article with [briefs/article-agent.md](briefs/article-agent.md), at most three at a time.
- Never launch the Workflow tool without Khalid's explicit opt-in. Plain subagents (the Agent tool) are fine.

## 1. Opening questions and the teaching plan
1. Ask the opening questions in [../understand/reader.md](../understand/reader.md): which topic, his level (usually "from zero"), which of the four goals (build, internals, judge and debug, interviews and design), what evidence is allowed (local only, GPU or CPU only, Docker or not, paid APIs or not), how free you are with the old children (reuse, restructure, retitle, merge, retire), where the root goes and what happens to overlapping live pages in other topics, and how he wants to review. Ask only goals and preferences; decide the curriculum yourself ([../understand/reader.md](../understand/reader.md), "teach, don't ask scope").
2. If the topic already has pages, map each to the plan ([../page-kinds/migrate-or-fold.md](../page-kinds/migrate-or-fold.md)): a floor of facts to carry or correct, never the scope.
3. Research until you can teach the spine yourself ([../understand/research.md](../understand/research.md)), then write the plan ([../understand/curriculum.md](../understand/curriculum.md)): the spine of the Reading tab, one running example, the labs (one per tab, usually five) plus a tool or model map, and the proposed children with one reason each. Present it; Khalid approves, rewords or drops children. He has often answered "All approved".

## 2. Scaffold commit
Create the root's `src/` from [../build/templates/](../build/templates/) as [../build/scaffold.md](../build/scaffold.md) describes: `build.sh`, `parts/01_head.html` (shared CSS), `parts/10_header.html` (title, subtitle with "Data as of <month year>", the tab bar), `21_js_rd_common.js`, the error box, `99_js_tabs.js` with a storage key `{{PREFIX}}-tab`, one placeholder part per tab (`31_tab_<key>.html` ...), Reading placeholders and `39_tab_more.html`. One child folder per approved child with a README (title line, "Notion: pending" or the id, one-line status). Build it once and run `checkpage.sh` on the empty shell. Commit: "Topic: <name> root scaffold and N child folders".
- Write scaffold loops in `sh`, not zsh, or list names explicitly: zsh does not split words in `for x in $list` and once created one wrongly named placeholder file (2026-10-14).

## 3. Register the children
- When Notion is connected: create each child's Notion link page and `pages.json` entry as the `sync-kb-github` skill says (A new page; an existing page the child replaces keeps its id), and write the id into its README. `python3 html_utils/learning_map.py check` must pass. Commit: "Register the N children of Topic: <name>".
- When Notion is disconnected: keep "Notion: pending" in the READMEs, tell agents to name siblings in plain text and list those mentions in their reports, and wire links later (step 10). Two topics (ML infra, generative) were built entirely this way on 2026-10-16/17 and registered in one commit when Notion came back.

## 4. Scratch, scripts and briefs
- Choose the topic's scratch dir `{{SCRATCH}}/{{PREFIX}}` inside the session scratchpad. Copy [../scripts/guard.sh](../scripts/guard.sh) and [../scripts/lock.sh](../scripts/lock.sh) into one shared tools dir of the scratchpad (the briefs call it `{{TOOLS}}`) so every topic running on the machine shares the same locks.
- Fill the templates: [briefs/common.md](briefs/common.md) (rules every agent on the topic follows), [briefs/tabs.md](briefs/tabs.md) (one entry per root agent: setup, labs, map, read). Save them as `{{SCRATCH}}/{{PREFIX}}_common.md` and `{{PREFIX}}_tabs.md`, and keep a durable copy outside the scratchpad and outside the repo (a reboot wiped the scratchpad on 2026-10-15; the briefs survived only because copies existed elsewhere). The filled briefs contain the scratch path, so they never go in the repo.
- Launcher prompts stay short: who the agent is, the two files to read in full, which section is theirs, their prefix, what to report. The rules live in the brief, once.

## 5. Wave 1: setup, Reading and map in parallel
- **Setup agent** (heavy): builds the shared env (`{{SCRATCH}}/{{PREFIX}}/venv`, Python via uv, `UV_CACHE_DIR` shared), downloads data and models (Hugging Face models in `~/.cache/huggingface`, durable), defines the running example and shared code in the root's `src/data/` (README.md, manifest.json, loaders, tiny models), smoke-tests each model under the bench lock, records versions and licences in `FACTS.md`, and writes `{{SCRATCH}}/{{PREFIX}}/SETUP.md` whose last line is `READY`.
- **Reading agent** (light): writes the Reading and Further reading tabs from research, leaves numbered TODOs for lab numbers in `src/read/todo.md`.
- **Map agent** (light): the tool or model map tab (status, licence, dates, verified live). If it needs the env for small checks, it scripts them as pending and is resumed after READY; it must never idle waiting for READY (2026-10-14: a map agent idled about 20 minutes).
- When SETUP.md says READY: verify (privacy grep, file sizes, README reads well), commit `src/data/` with explicit paths.

## 6. Labs after READY
- One agent per lab, briefed by its `tabs` entry. At most about four agents at once, at most three doing heavy work (a GPU job counts as one), and only one GPU-bound agent at a time ([../evidence/resource-safety.md](../evidence/resource-safety.md)). Start CPU or light labs beside the single GPU lab.
- Order labs so the ones whose recordings others reuse go first (for example the diffusion lab before the flow lab, which compared against its checkpoints).
- Each lab's report goes into the memory log: the Reading numbers it produced, corrections to other tabs, fixes for `src/data/README.md`. These become the Reading agent's TODO fill and the **ROOT FIX LIST**.
- Watch the page size as labs land: the root should stay under about 1.5 MB. When it nears the limit, give the remaining labs a data budget (2026-10-17: "each lab at most 120 KB of data") and ask earlier labs to trim.
- When all labs are in, resume the Reading agent (same agent, SendMessage) to fill its TODOs from the labs' `out/` files and apply the Reading corrections. Commit.

## 7. The child brief, after the labs
Write [briefs/child.md](briefs/child.md) once the labs exist, because children must reuse and agree with them: STATE OF THE PARENT (which labs, where their recordings and checkpoints are), known findings to respect (the surprising measured facts every child must not contradict), SIBLINGS with ids, and one entry per child (title, depth beyond the lab, labs to build, what to measure, what to reuse). Append new dated rules to the end of the brief as incidents happen and tell running agents.

## 8. Children
- About four at a time, at most three heavy, one GPU. Launch children whose parent lab is finished first.
- Each child's report adds to the ROOT FIX LIST (corrections to the root, cards and reading times, links to add) and lists sibling mentions to wire. Settle disagreements between children (two children measured different positions for the same effect on 2026-10-17: state both with the reason, or neither).
- Commit each finished child with explicit paths after verification (section "Verify before committing"). If Notion ids exist and Khalid is happy for pages to go live, publish each child as it finishes; otherwise publish all at the end.

## 9. Root fix pass
One agent with [briefs/fix-pass.md](briefs/fix-pass.md): the ROOT FIX LIST as lettered items, each checked against the child's or lab's own files before writing, plus the child cards (title, reading time, one line). Edits only root files. Commit.

## 10. Link wiring
When all child ids exist, one agent with [briefs/link-wiring.md](briefs/link-wiring.md) turns every plain-text sibling or child mention (root `src/read/links_todo.md`, children's notes and parts, "being built" cards) into `{{text|n:<id>}}`, rebuilds and checks every page. Commit.

## 11. Publish
The lead, with the `sync-kb-github` skill (checks, commit, push, Notion link pages), then adds the topic's concept owners to `technical_knowledge_base/OWNERS.md`.

## 12. Close
- Final memory-log line: what is live, commits, reading times (flag a map root over 30 minutes or a map child over about 45; a course lesson has no time budget, contract Length), what Khalid must do (delete "TO DELETE: ..." pages), open items.
- Delete scratch of finished, published work (venvs, large intermediates, `uv cache prune`), keeping what an open fix still needs. Stop containers you started.
- `python3 html_utils/check_stale.py --about <topic folder>` passes (step 7 under "A course").

## A course: a from-zero topic taught as lessons
Sections 1 to 12 describe a map root and its children. A from-zero topic is a course ([../understand/curriculum.md](../understand/curriculum.md), [../page-kinds/topic-root.md](../page-kinds/topic-root.md)); the RL rebuild of 2026-12-16 ran it this way (plan in `topic_rl/src/course.md`):
1. **The course plan** in the root's `src/course.md`: lessons in order, each with its question, its stage of the running world, its slogan, its core path, what moves to Advanced and the reader's known questions (as examples of gaps, never a checklist). Khalid approves it.
2. **The running world first**, by one setup agent: its spec and canonical numbers in the root's `src/world/README.md`, a reference implementation, the browser engine and drawing code every lesson includes, and a check that the two agree number for number. Names must not collide with the subject's notation (curriculum.md). The lead checks a few numbers by hand and reads the world's screenshots before any lesson starts.
Every lesson is written by an author subagent and reviewed by the lead and fresh reviewers: the lead never writes a lesson it will review (the "Single page" section below is for pages that are not course lessons). Lessons may be built in parallel before the earlier ones are published: an earlier lesson not rebuilt yet is given as its course-plan paragraph.
3. **A pilot of two lessons** (the root's lesson 0 and one typical lesson) with the lesson brief ([briefs/lesson.md](briefs/lesson.md)), in parallel. Each goes through [../build/review.md](../build/review.md) round by round: the lead extracts the text (`html_utils/lesson_text.py`), runs the cold read, the checker and the expert read in parallel, and sends the same author agent one combined fix list; rounds stop by the review's stopping rule. Publish the pilot, tell Khalid, and fold what the pilot taught into the brief, the contract and [../lessons.md](../lessons.md) before the other lessons start. Khalid's reading of the pilot can change the rules (the named headings came from it).
4. **The other lessons**, at most about four agents at once, each reviewed the same way and published as it passes; an earlier lesson not rebuilt yet is given to agents and reviewers as its course-plan paragraph.
5. **The synthesis page** (reference shape, step 3 of the review only), built when the lessons it compares exist; it takes over the root's old map and atlas tabs.
6. **The wiring pass**: the course list on lesson 0 with each lesson's reading time, Further reading, `pages.json` order and `prereqs` (each lesson's prerequisite is the one before), the synthesis page's Notion link page, `check_times.py --fix`, then publish.
7. **Nothing stale, the last step (Khalid, 2026-12-22)**: with every page built, `python3 html_utils/check_stale.py --about <topic folder>` ends with 0 TITLE, 0 ANCHOR, 0 PAGE and 0 TIME, and its notes are read one by one. It finds links that still use a former title of a page (from the git history of `pages.json`), links to section ids that are gone, unknown page ids and outdated reading times. It cannot see a quoted section number or a sentence about what a page teaches: search other pages for the names of sections that moved. A topic is not finished before this passes and its result is in the report to Khalid; findings on pages that another session is editing go to that session as exact lines. Run it also after every retitled or moved page.

## Lead rules
- **Never idle; watch, don't poll** ([../evidence/resource-safety.md](../evidence/resource-safety.md), Waiting): while agents run, review landed work, write the next brief, verify reports, update the log; one watcher per long job, and resume the agent with SendMessage when its marker appears.
- **Stop re-reports.** An agent waiting on a long run tends to send status report after status report, each waking the lead. Tell it: "no more status reports; stop your own watcher (kill only PIDs you started; leave the run going) and end your turn; I will message you at ALLDONE; report once after that" (2026-10-17).
- **Stage explicit paths.** Never `git add -A` (or `git add` of a whole topic or a root's folder, which holds its children) while agents are working: it once swept a map agent's unfinished files into a commit. Commit with the command in the `sync-kb-github` skill.
- **Agents never** commit, publish, write to Notion, edit `pages.json`, or edit folders they do not own; they suggest changes in their reports. The lead commits and publishes.
- **Git one at a time.** Only one process (you or the publish agent) does git operations at any moment; `git pull` before the first commit of a session.
- **Keep the brief the source of rules.** When an incident teaches a rule, append it (dated) to the common or child brief, message every running agent once, and add it to [../lessons.md](../lessons.md) if it is not topic-specific.
- **Resource first.** Run `guard.sh` before launching a heavy agent; if it prints HIGH, launch only light work ([../evidence/resource-safety.md](../evidence/resource-safety.md)).

## Verify before committing an agent's work
1. `git status --short` limited to the agent's folder: nothing outside its ownership changed.
2. Privacy grep on everything to be committed ([../build/checks.md](../build/checks.md), Privacy) and read every hit.
3. `checkpage.sh` passes ([../build/checks.md](../build/checks.md)); look at the screenshots of the tabs it touched.
4. No `__pycache__`, `.shots`, MP4s, PDFs or files over about 1 MB; page size within budget.
5. The report's numbers match the files (spot-check two), and the reading time is stated.
6. Commit (`sync-kb-github`), then note the commit in the memory log.

## Interruptions
- **Network outage** (API errors such as ENOTFOUND): agents stop. When the network is back, resume each with SendMessage ("the network dropped; continue from where you were; check what your last step finished"). Never start a fresh agent for half-done work: the old one has the context (2026-10-14).
- **Usage limit**: agents stop mid-turn. After the reset, resume each with SendMessage the same way (2026-10-17).
- **Notion disconnected**: keep building; ids pending, plain-text sibling mentions; register, wire and publish when it returns.
- **Reboot**: the scratchpad is gone (envs, models outside `~/.cache`, run outputs, locks). Check `last reboot` before trusting scratch after any gap; rebuild tools and envs from the briefs; re-run only what a page cannot rebuild from its `src/`.
- **An agent hands back mid-run** (watchdog or its own choice): keep its run going, set one watcher, resume the same agent with its finishing list when the run ends.

## The memory log
Keep one memory file per topic in Claude's project memory folder (`<prefix>-topic-in-progress.md`, frontmatter type project) and one line in its MEMORY.md index. Add a timestamped line at every event: answers to the opening questions, scaffold and register commits, each agent launched (key and agent id, so it can be resumed), each report's findings, numbers for the Reading and the ROOT FIX LIST items, incidents and the rule they produced, what runs and what is left. A new session must be able to resume the topic from this file alone.

## Single page (no team)
- **One child under an existing root:** read the root and siblings, fill [briefs/child.md](briefs/child.md) for one child (or work directly with [../page-kinds/topic-child.md](../page-kinds/topic-child.md)), register it if new, build, verify as above, publish with `sync-kb-github`, then add a card and a link on the root and republish it.
- **One paper:** [../page-kinds/paper.md](../page-kinds/paper.md) directly, or one agent with [briefs/paper-agent.md](briefs/paper-agent.md); publish with `sync-kb-github`.
- **Many papers:** one agent per paper with [briefs/paper-agent.md](briefs/paper-agent.md), about four at a time; for each finished page re-run `checkpage.sh`, look at the screenshots and publish it with `sync-kb-github`.
- **Rebuild an existing page** (condense, restructure, re-visualise): one agent per page with [briefs/rebuild-page.md](briefs/rebuild-page.md), a topic's children first (they are the owners), its root last. Then make the topic agree with itself: retire root passages a child now carries (ledger `owned:`), fix child cards and quoted reading times (`python3 html_utils/check_times.py --page <page>`), and stale tab links.
