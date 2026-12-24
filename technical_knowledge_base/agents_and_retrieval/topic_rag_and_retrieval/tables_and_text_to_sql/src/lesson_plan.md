# Plan of lesson 18, "Text-to-SQL: when the answer is in a table" (2026-12-24)

- **Question.** "How many of our claims are contradicted by a study from after 2010?" No passage holds that number. How does an assistant answer from tables?
- **World.** wren and the 300 test claims, now with a small database: claims, studies (283, with journal and year), verdicts (339 rows, the marks people made in SciFact). The true answer is 33. Running claims: obesity (873, contradicted by five studies), prisoners (1270). Beyond wren's world: BIRD's 498 questions on 11 databases with corrected answers.
- **From where to where.** Can already: search, merge, rerank, prompt, cite, let a model use a search as a tool. Leaves with: text-to-SQL end to end, what to put into its prompt, how to keep it safe, how to distrust a number that came back without an error, and when a table simply goes into the prompt.

| section | question | core idea | visual | numbers from |
|---|---|---|---|---|
| start | a number that stands in no passage | | the three passages found, wren's fluent answer | wren_ask |
| 1 | why can't a search count? | aggregate question | 339 squares, what the search brought (switch 10, 50) | wren_ask |
| 2 | who does the counting? | text-to-SQL | the query on six real rows, clause by clause (plays) | wren.sqlite |
| 3 | what must the model be told? | schema, example values, note | right answers for four prompts | bird_told |
| 4 | which tables go in? | schema retrieval | 75 tables: how many shown, is the needed one there, right answers | bird_tables |
| 5 | what if the query fails? | repair loop | the story's query, error, second query | extra, bird_again |
| 6 | it ran: is it right? | silent error | the seven rows behind a wrong 7 | wren_ask, hand, agree |
| 7 | does a table always need a database? | table as text | right answers by table size, look up against count | table_text |
| 8 | what if the question needs words and numbers? | | 64 claims: the word test against wren's reading | cancer |
| 9 | which one when? | | table | |

- **Order of definitions.** aggregate question, row (1); table, column, query, SQL, SELECT, WHERE, JOIN, COUNT(DISTINCT), GROUP BY (2); schema, example value, note, range (3); schema retrieval (4); repair loop (5); silent error (6); Markdown and HTML table (7).
- **Wrong ideas met on the page.** "Turn the rows into passages and search them." "It ran, so it is right." "Fewer tables in the prompt are always better." "A model can count what it sees."
- **Not here.** SQL itself (Databases course), tables out of PDFs (lesson 10), choosing between tools (lesson 14), graphs (lesson 17), permissions (lesson 19).
