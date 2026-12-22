# Expert check of the final polish, lesson 9

Read against the built page, `text_v6.txt` and the full text including Advanced. No server was started; Postgres and asyncpg facts come from their source and documentation.

## Errors
None found.

## Doubtful but defensible (all optional)
1. **3, asyncpg**: right, but section 3's Sources do not name it, and asyncpg has no timeout unless one is set. Fix: "as the driver asyncpg does when a timeout you set runs out"; add to Sources "asyncpg 0.30, `protocol.pyx` (`_on_timeout`)".
2. **8, billing row**: `pg_stat_activity` must be read on the primary. A prepared transaction (`PREPARE TRANSACTION`) leaves that view and shows only in `pg_prepared_xacts`. Postgres disables them by default, so this app is safe. Fix, if wanted: "(`pg_stat_activity` on the primary shows ...)".
3. **6, "a regular comparison of all copies"**: in Cassandra this is repair, which normally has to be scheduled. No change needed.

## Checked and correct
- **List of changes**: complete; the Advanced text is unchanged. No trim dropped a definition or a reason used later. "3 only if the copies agree later" remains in the closed box.
- **2**: the idea, functions and order match the printed code (commit, then position; replica if replayed >= position, else primary). "Too strict, never too weak" is right.
- **3**: on timeout asyncpg sends a cancel and raises `TimeoutError`. Postgres 17 then ends the wait with a warning, and the commit stays. This fits the next paragraph ("unknown").
- **5, phone call**: right under both models, because the rename had returned before the call.
- **5, "Read from" table**: I reran a copy of the author's model; output identical. None; all four; 1, 2, 4; 1, 2, 3. Short names match the histories, and both headings now ask the same question.
- **5, "only these two"**: agrees with section 8: own messages and shown balance need read-your-writes, shared conversations monotonic reads. The primary rows need more than causal, which "Of causal" leaves open.
- **6**: 2 and 2 of three survives any one dead machine for reads and writes; 3 and 1 stops writes.
- **7, etcd**: right for default (linearizable) reads; the stale-read option is stated below the table.
- **8, order of steps**: right: wait, note the position, then sum. An idle open transaction still shows its start (`xact_start`), and so does a commit waiting for its replica.
