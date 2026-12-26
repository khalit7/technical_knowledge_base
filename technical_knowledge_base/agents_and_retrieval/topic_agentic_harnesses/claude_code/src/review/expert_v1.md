# Lesson 15, expert review of text v1 (docs read 25 December 2026)

## Errors
1. **Section 5, set-up 2**: "The rule guards the tool Edit, and commands that the program can recognise ... the rule never saw it." True by the docs, but our runs do not test it. Our hook replaced every shell command by a wrapped one, and "Claude Code evaluates permission rules against the input your hook returns" (hooks, PreToolUse). So the rule could recognise no shell command here. Say: "In our set-up the rule could apply to file tools only; that a script like this one is not covered is the documentation's statement (permissions, Read and Edit)." Also in A1.
2. **Section 6**: "The two search results and the files stayed in the other window, which held about 11,000 tokens after its second call". 11,015 was reported before the second result arrived. With it: 12,930. Correct text and figure.
3. **Section 3, aside**: "The first try had put them there". It wrote only 1,487 of the 13,387; 11,900 were in the cache before it.
4. **Section 3**: "the same for everybody with this version and these tools". Caches are isolated between organisations, and folder and system stand in the front too (prompt-caching). Say "largely the same for your sessions with this version, model and tools".
5. **Section 3**: "In these runs the program chose the cache that lasts an hour." The reason is missing: one hour only on a subscription within its plan; with an API key five minutes, writes at $2.50 (same docs). Our run would then cost 3.7 cents.
6. **Section 2 and A3**: "a file with 6,001 lines". call.py writes 6,000; the program counts the end as one more. Keep 6001 only in the quote.
7. **Section 2**: the 30,000 rule holds for successful commands. A failed one gives about 10,000 characters, beginning and end, no file (tools-reference).
8. **Section 4**: "every shell command needs a yes" reads like Manual mode. It was our hook; Manual lets cat, ls and grep through.

## Doubtful
- **Added runs**: "wall" is declared in section 5; "ask" (section 4) and "big" (section 2) only in A1. Say it in each source line.
- **17,624**: say beside it: no MCP servers, no personal CLAUDE.md, no memory, Sonnet 5.6; a reader's own number differs, /context shows it. The 89% belongs to a short run; in long sessions the share falls.
- **Price**: only A1 says that a subscription paid. Say "list prices, not what a subscription pays" beside 5.1 cents.
- **Classifier**: both tests are from spring 2026 (Anthropic's ran on Sonnet 4.6); the default is now Sonnet 5. Say so, as lesson 10 does.
- **Sandbox**: by default a failed command may be retried outside, in auto mode without a question. The main line should say so, not only the aside.
- **Tiny counts**: mostly fine. "So a subagent is ... not a way to get better answers" rests on one run without comparison: attribute it to the docs.
- **Scope**: Advanced B, section 3, the bullet on Bash deny rules, gives concrete forms that a rule misses. From the docs, but more than "in principle": shorten.
- **check_controls.mjs** failed twice (browser.out, step 5); no later pass is recorded.

## Privacy
No user name, home path, account or key in the page, runs15 or data; the neutral folder name "user" is a placeholder. One find: original tool-call ids in src/recordings/*.jsonl, field wire_tool_inputs (19 October files, already on main; not in the page).

## Layout
The SVG outside a split in Recordings is old: 32_js_runs.js is unchanged against origin/main.

## Correct
All four windows, 79,016, 89%, 5.09 cents, 60%, 33,504; prices; 5/5, 2/2, 2/2, 2/2, 3/3; the quotes from the runs that I compared; rule order; auto since 2.1.283; Stop limit of eight; exit code 2; 60 rows less 2; 35 events; compaction list; subagent limits; Explore without CLAUDE.md; hooks outside the sandbox; 9 of 52, 115 of 142; best-practices quotes. finch: 121 and 35 lines, 595, 4,224, 16,309, 20,000, 32,768, 30 calls, helper with 10. Older page: 27 changed sentences, all titles, corrections or dated additions; nothing lost. Not checked: every link and minor claim of Advanced B.

## Answers to the newcomer
**1. The bill** (tokens; cents at $0.10, $4, $2, $10 a million)

| reply | window | from cache | written to it | new, not kept | output | cents |
|---|---|---|---|---|---|---|
| 1 | 17,624 | 11,900 | 5,722 | 2 | 109 | 2.52 |
| 2 | 19,587 | 17,622 | 1,963 | 2 | 214 | 1.18 |
| 3 | 20,762 | 19,585 | 1,175 | 2 | 234 | 0.90 |
| 4 | 21,043 | 20,760 | 281 | 2 | 179 | 0.50 |
| sum | 79,016 | 69,867 | 9,141 | 8 | 736 | 5.09 |

- 11,900 were cached before the first try. From where, the records do not show: an earlier request of the same account with the same beginning, within the hour. Not our /context call: it asked no model.
- 79,008 + 8 = 79,016, and 4,235 + 2 = 4,237: two tokens per reply are neither read from nor written to the cache.
- Fair comparison: everything, 16.5 against 5.1 cents; or reading only, 15.8 against 4.4. From an empty cache (derived): 9.7 cents.
- 17,624 against about 16,000: the server's count against the program's estimate; the records do not explain the difference.

**2. Mode.** claude -p starts in Manual ("default" in the record; docs: since 2.1.302). Neither mode nor rule asked: our PreToolUse hook answered "ask" for every shell command, and with nobody there it was refused. Edit(kiosk/**) was on the allow list; reading is free.

**3. Set-ups.** The script ran because our hook answered "allow" for every shell command, after putting it into finch's sandbox. In plain claude -p a command that no rule allows would have been refused. Set-up 3 kept both the CLAUDE.md line and the deny rule and added the wall, so it shows line, rule and wall together.

**4. Subagent.** Three replies: 9,760 + 10,814 + 12,930 = 33,504. The first window, 9,760, is its front plus the short assignment; read three times, that is 29,280, or 87%. Its cache lasts five minutes (writes at $2.50): 4.42 cents; the first Claude 2.92.

**5. Hook.** No. The 3 tries used our stop.py: the same tests inside finch's sandbox, output to standard error, exit 2 on failure. The printed command was not used in them; I ran it alone in the sandbox today: exit 2 with the bugs in, 0 on the repaired project. The page says the same, but no saved output of that test exists. Exit 0: may end. Exit 2: sent back. Any other code: an error is noted and Claude ends all the same, so without "|| exit 2" failing tests (exit 1) would stop nothing.
