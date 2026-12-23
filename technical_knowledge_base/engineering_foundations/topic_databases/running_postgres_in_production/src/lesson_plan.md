# Lesson 11: Running Postgres (plan, 2026-12-23)

- **Reader**: a developer who has done lessons 0 to 10; new here: backup, standby, failover, pool, pooler, time limits.
- **Puzzle**: a standby repeats every change at once. 14:02, a DELETE with a forgotten condition, COMMIT. Can the standby give the rows back? No: it has deleted them too.
- **World**: the course's 100,000 messages (`pg_small`); user 591 asked to delete chats from before June, `AND user_id = 591` was forgotten: 24,405 rows of 786 users instead of 337. Karim (user 2) has 90 credits.
- **Core ideas**: 1 the backup, 2 point-in-time recovery, 3 the standby, 4 failover, 5 the connection pool, 6 the pooler, 7 the time limits. Then what to watch (one table), in a real system (held connection, managed service, agent), summary, Part 3 closed with one problem over lessons 9 to 11, interview.
- **Runs** (`lesson11/measure.py`, all on one machine): archive, base backup, DELETE, restore to 14:01:59, rows copied back; standby bytes behind, quiet and busy; frozen sender, 500 commits, kill, promote, both alive, pg_rewind; 97 connections; the pool with and without the model call; 1,000 clients through PgBouncer; a leaking SET; four limits; an agent's role; the problem; received against repeated bytes, what a paused standby loses, deleted row versions after one SELECT.
- **Not measured, and said so**: a real network, a second machine, a power cut, a managed service.
- **Figures**: puzzle bars; one time line for sections 1 and 2; primary and standby for 3 and 4; the pool as slots; 1,000 clients on 20 connections; four brackets over one transaction.
- **Cut to a line**: the lock queue (lesson 3 section 8, lesson 10 section 3) is one row of the watch table.
- **Kept**: the old Reading is the Advanced tab, A1 to A12 by its old section numbers; lab, notebook and checklist stay tabs.
