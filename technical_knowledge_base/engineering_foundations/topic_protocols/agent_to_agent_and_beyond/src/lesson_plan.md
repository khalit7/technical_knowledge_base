# Lesson 19, Agent to agent: plan

Question: how do you hand a whole task to someone else's agent? Slogan: "A task has a state; a call has an answer."
Puzzle: "Paint the sky." is answered with "At which hour?". Where does a question back fit, a long wait, a picture in three pieces? Answered in sections 3 (the number), 4 (states) and 5 (pieces, broken connection).
Running instance: one painter, painter.test, a scripted A2A agent (`lesson19/painter.py`); no model is called.

| # | Core idea | Worked instance | Evidence (lesson19/out) |
|---|---|---|---|
| 1 | Call or task: who knows how it is done | the red sky: 4 working tool calls, or 2 messages | tools, whole |
| 2 | The card | three fields of the painter's card | card |
| 3 | The task and its number | both messages raw; without the number a new task; 82 = 80 + 2 | raw, others |
| 4 | States, in three groups | REJECTED, FAILED, a message to a finished task (-32004) | others, box |
| 5 | Results in pieces | hang up after layer 1, GetTask, SubscribeToTask | leave |
| 6 | A stranger's agent: who checks what | his words, his card and its key, "Task not found" for Ben | login |
| 7 | A person's yes | AUTH_REQUIRED against INPUT_REQUIRED; the page with and without a password | album, album_open |
| 8 | MCP, A2A or neither | one table, three questions | |

Live box after section 4: every order, and every method in each of seven states; recorded.
Tempting wrong ideas: a task is a slow call; the card proves something; a refusal is an error; the connection is the task; a sentence can be a permission.
Not here: several agents of one's own, prompt injection, the agent's loop (agents course); login (15, 16, 18). The page before the course is the Advanced tab.
Closes Part 6: recap table and one combined problem. Next: lesson 20.
