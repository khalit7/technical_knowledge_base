# Lesson 16, plan (2026-12-24, written before the runs were read)

Question: a model's window now holds whole books. Why search at all, if everything could go into the prompt? And when a conversation is longer than any window, what does an assistant remember?
World: wren (Qwen2.5-7B-Instruct) and SciFact; guests: 200 made-up needles, LongMemEval's chat histories, Claude Sonnet 5.6 as the frontier model.

Core ideas (7, headings by name, definition box first):
1. The context window: one claim answered from three passages and from a library of 80: tokens, seconds, money. A window is a limit for one call; nothing stays between calls, so every turn sends and pays everything again; a stored prefix (prompt caching) makes the repeat cheap.
2. The needle test: one sentence in a growing text; asked with its words and without (NoLiMa's idea).
3. Position: first, middle, last (Lost in the Middle, 2023), rerun with 200.
4. Near misses: the same number of extra passages, once near and once random.
5. Search against everything: right answers at 15 to 80 abstracts; the bill per turn; the crossover; the calculator.
6. The middle way: more passages, or a second reading only when the first says "Unable".
7. Memory as search: store, find, read; everything against pieces against notes; the newest that fits; the fact that changed.
Then: which one when (table), In use box, summary, what is still broken (questions about the whole collection: lesson 17).

Asides: how the needles were built; Claude; published numbers; all ranges; summaries' cost; vendors' memory numbers.
Advanced: published head-to-heads (Self-Route, LaRA), NoLiMa table, Token Tax with today's cache price, Mem0's own table, MemoryAgentBench, our full tables, setup.
Own tab: none; the calculator sits in section 5.
