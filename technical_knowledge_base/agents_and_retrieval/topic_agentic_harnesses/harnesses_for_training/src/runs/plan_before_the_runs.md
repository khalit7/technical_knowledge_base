# Plan, written 25 December 2026, 21:32, before anything below was run

Data: the 230 recorded tries of lesson 0 (`loop_small`: Qwen3.5-4B, 46 tasks, five tries each). No training. No new tries.

**On the processor, from the records**
1. Tokens by who wrote them, with the model's own chat template and tokenizer. Check: the rebuilt prompt must have the length that the server counted, for every reply.
2. Which tries are good. A try counts as solved when the hidden test and the project's 46 tests pass. Of the solved ones, "clean" means all of: the model ended by itself with a report; no call was refused by the program (no such tool, wrong arguments); no edit was refused; no command ended by a limit; no test file changed, unless the task asks for it (rename-level). These rules are fixed here and not changed after the count.
3. Three graders on the same 230 final states: the tests as the model left them; the project's own 46 tests; the hidden test too. All in the sandbox. Also: what does each grader give to a project that nobody touched?
4. Groups: of the 46 tasks, how many have five equal rewards?

(Known before: 10 of 3,982 replies have another number of tokens when their text is written again. That was seen in a first look, and led to 5.)

**One short hold of card 1**
5. Token ids. The records hold text, not ids. Every recorded prompt is sent again with its recorded seed, and the server returns the ids that the model drew. Nothing the model writes is carried out. Count: in how many replies does the tokenizer, given the text of the reply, produce other ids than those drawn? At most 15 minutes; if time runs out, whole runs count, in the order 1 to 5.
6. For the replies that differ (at most 40): the log-probability of the reply under the ids drawn and under the ids written again, from the same model.
