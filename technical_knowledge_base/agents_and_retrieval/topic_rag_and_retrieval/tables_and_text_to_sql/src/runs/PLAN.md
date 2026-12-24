# Runs of lesson 18 (Tables and SQL): the plan

Written on 2026-12-24, before any model run. Later changes are dated at the end.

**Question.** What does an assistant need to answer from tables, and how do we know that the number is right?

## Data
- **wren's records** (`make_db.py`): three tables, 300 claims, 283 studies, 339 verdicts (claim and study pairs). 40 questions with one value each (`wren_questions.py`), written before any model saw them: 20 counts, 8 comparisons of groups, 2 others, 10 lookups.
- **BIRD Mini-Dev, corrected**: Arcwise-Plat (question, note and SQL corrected by Jin et al., 498 questions, 11 databases). CC BY-SA 4.0. Beside it the uncorrected questions, notes and queries that the same file records, only to see how a score moves. Not used for a run: BIRD's own revision of October 2026.
- **Spider 1.0**: the 100 questions of the old page, only to repeat its schema retrieval.

## Models
Qwen2.5-7B-Instruct (wren), greedy, vLLM 0.35. `claude -p` (alias opus), 100 BIRD questions drawn with seed 18, and the 40 wren questions: at most 150 calls.

## What is counted
**Right** on BIRD: the set of rows equals the reference's set of rows (BIRD's own rule, columns in order). Beside it a looser rule: columns in any order, extra columns allowed, numbers equal to 4 significant digits after rounding. On wren: one value, equal after rounding to 2 decimals; text equal in lower case. Each query runs read only, at most 30 s.

## Runs
1. **Retrieval against SQL, wren's 40.** Each verdict record written as one line of text (claim, study, journal, year, verdict), searched by BM25 and MiniLM merged (lesson 7): first 3, 10, 50 records in the prompt; all 339 records in the prompt; text-to-SQL. Counted apart for lookups and for the 30 others.
2. **What the model must be told, BIRD, 498.** No schema; tables and columns (CREATE TABLE); + three example values for each column; + the note on meaning; + both. Main comparisons: values against none, note against none, both against schema alone. Added: both and the columns' descriptions.
3. **Many tables.** All 11 databases in one pool. The prompt holds: the question's own database; all tables; the first 3, 5, 10, 20 tables by bge-small on "table in database: columns"; only the tables that the reference uses. Everywhere the note, no example values (they would not fit). Counted: are all needed tables there, tokens, right answers, and right answers when a needed table is missing. The query for the search is the question alone.
4. **Repair.** Run 2's best prompt (both). A query that ends in an error goes back with the error message, at most 3 times. Control: the same queries go back with "That query failed. Write it again." and no message.
5. **Does agreement tell?** Run 2's best prompt, 5 more queries for each question at temperature 0.7. How often is the greedy answer right when 0, 1, ... 5 of them return the same rows?
6. **By hand**: 40 disagreements of run 2's best prompt, drawn with seed 18: model wrong, reference wrong, question open, or only another form of the same answer.
7. **A table as text.** Tables cut from wren's records with 5, 10, 20, 40, 80, 160 rows (study number, journal, year, verdict; 60 tables for each size, seed 18). One lookup and one count for each. As Markdown and as HTML; at 40 rows also CSV and "column: value" lines. Compare with a query on the same table.
8. **Words and numbers.** "How many of the contradicted claims are about cancer?": LIKE '%cancer%'; wren labels each of the 64 claims; labels by hand first.
Ranges: 95%, paired over questions, 10,000 redraws; for BIRD also with whole databases drawn (11, so rough). What the range cannot separate from 0 is reported as "cannot tell".

## Additions, 2026-12-24, after the first results of runs 1 and 7
- Run 1, all 339 records in the prompt: many answers were cut at 1,500 tokens, so asked again with 5,000.
- Run 7: wren counts at once, without writing anything down. Second arm: "First write out every row that counts". It was thought of after seeing that the plain counts were short; the sizes, tables and questions are the same.
- The story's question: the query of the prompt with values and note ends in an error; it is shown once as an example of the repair.
- Claude with all 339 records in the prompt: 5 of the 40 questions (0, 1, 7, 19, 25), all counts, chosen before its answers; the calls stay under 150.
- Run 6: the 40 disagreements were drawn from arm "both" (seed 18). All 12 disagreements of Claude were read too (not planned).
- wren's longer answers for all 339 records, and reading Claude's 12 disagreements: added after the first results, said on the page.
- The most frequent result of all six queries of run 5 ("vote"), the database of the first table shown whole, the count of agreement among the queries that ran, right answers after each round of repair, and why 26 answers were right without a needed table: counted from the saved answers after the first results. No new model runs.
- Case 726 of the hand reading was moved from "wrong" to "open question" after the expert's review.
- Round 2 of the review: five tables against three, ten against three, and the first table's whole database against the ten best (with their ranges): counted from the saved answers after the first results. The 33 is also counted by a program that reads the 339 lines, and without the JOIN to claims.
- Round 3: how many of the 116 questions are complete when the tables named by, or naming, a found table are added (`named_tables.py`): counted from the saved lists after the first results; no answers were made.
