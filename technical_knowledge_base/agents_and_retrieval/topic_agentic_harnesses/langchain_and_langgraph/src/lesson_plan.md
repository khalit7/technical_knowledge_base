# Lesson plan: State and LangGraph (lesson 14)

**Question**: how does an agent survive a crash, or wait for a person?
**Slogan**: Not the program goes on. A new one starts, and reads what the old one wrote down.
**Prerequisites**: lesson 0 (finch, the loop), lesson 1 (tool calls). Lesson 13's run is only mentioned.

| Section | One idea | Failure first | Evidence |
|---|---|---|---|
| Start | five steps, killed after three | the program is gone in the middle | `run/crash.py` |
| 1 State | the list of messages, and it dies with the program | started again: 8 replies, the edit refused | "nothing saved, killed after step 3" |
| 2 Checkpoint | the list in a file after each step (not weights) | | `run/saved.py`: 5 replies, each action once |
| 3 Safe to repeat | the gap between doing and saving | the shop has two messages | 19 moments, 4 gaps; 46 of 619 real edits would change the file again (`run/twice.py`) |
| 4 Key | the same name after the crash; decision saved first | a random name is new after the restart | `run/keyed.py`: 27 moments, always one message |
| 5 Look again | the world is not in the list | another computer: "Repaired" is sent, nothing is repaired | "saved, other computer"; `run/edit_again.py` |
| 6 Waiting for a person | write the question down and end | a program that waits all night | `run/asks.py`, `run/person.py`: yes, no, files changed overnight |
| 7 Graph | node, edge, super-step, checkpointer: our own parts | the gap is still there | `run/graph.py`, `run/again.py`: three moments, three settings; another reply in the second start gives two messages unless "sync" |
| 8 Resumed node | from its first line | the owner has two messages | `run/pause.py` |
| 9 Graph or plain loop | when it pays; snapshot or history | | facts and sources; no measurement exists |

**Not here**: several agents (9), typed libraries and create_agent beyond a closed box (17), memory across conversations (retrieval course), which actions should ask (10).
**The older frameworks page**: its section 3 (`rd-s3`) and the lab part "Durable execution" (`orch-s-dur`) stand whole on lesson 8's page (`plans_and_workflows`), so they are not copied here.
