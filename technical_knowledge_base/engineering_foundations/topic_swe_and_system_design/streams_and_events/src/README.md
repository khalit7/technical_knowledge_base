# src: Streams and events: Kafka, the outbox and sagas (lesson 8 of the SWE and system design course)

Build: `bash src/build.sh` (runs `lab/l8_data.py`, then concatenates `parts/` into `../index.html`, filling the `@TOKEN@`s from `out/l8.json` and the reading time from `reading_time.txt`). Checks: `sh html_utils/checkpage.sh <page>`, `python3 html_utils/term_order.py <page>` (terms in `terms.json`), `python3 html_utils/ledger.py check <page>`, `node html_utils/verify_layout.mjs <page>/index.html <shot dir>`. Storage key for the open tab: `l8-tab`.

## Built as lesson 8 (2026-12-22)

A new page. It takes over the event half of the earlier "Queues, streams and async work" page, which lesson 7 kept whole in its Advanced block A10.

- World: the event is "message sent" {message_id, user_id}, keyed by the user; the reader is a usage service with its own database that counts messages for the bill. Topic `messages`: 3 partitions, 3 brokers, 3 copies. The saga is "Upgrade to Pro" (payments, usage, e-mail).
- `lab/l8_printed.py` runs the code blocks exactly as the page prints them (relay, consumer, saga, a repeat and a second worker).
- Runs: `lab/l8_runs.py` (three repeats each, results in `runs/`), processes in `lab/l8_proc.py`, the code the page prints in `lab/l8_code.py`. Run it with `OWNER=swe-l8 KB_SCRATCH=~/kb_data/swe/scratch python -B l8_runs.py keys dual outbox cost order replay group join saga` (about 25 minutes, Docker on the CPU, under the world's docker lock). The broker's death (11.4 s) and Advanced A3's five variants are the course world's run (e), `../../src/world/runs/kafka.json`.
- Departures from the plan: the plan's "780 duplicates" was the probe's number and is not used; the duplicates and the 45 s silence are measured again here on 3 partitions. The event is per message, not per finished report, because lesson 7's job retry would hide the phantom event.
- The printed code leaves out the crash points and, in the relay, the test for an empty batch, and is wrapped for the page; the logic is otherwise the code that ran.
- The relay locks with FOR UPDATE and not SKIP LOCKED, unlike A10's, because two relays with SKIP LOCKED reorder a user's events (run `order`).
- From A10: `24_js_rd_part.js` (the partition widget, now on the run's own events, moved to Reading section 3), `26_js_rd_saga.js` and `28_js_rd_eos.js` (Advanced A6 and A4). Where each of A10's units went: `ledger.json`.
- Reading time (audit_pages): Reading 32 min, plus 7 in closed asides; Advanced 21 min, in closed blocks; Further reading 2 min.
- Found while measuring: a usage service that saves its offset after every event cannot keep up with 222 messages a second (its median event waited 18 s in a 30 s run), so the printed consumer saves every 20 events. The first join and group runs were discarded: their producer ran faster than the stated 300 events a second.

## Review round 1 (2026-12-22)

Three reports: a cold read (every section 4 or 5), a check of its explanations, and an expert check (5 errors, 3 doubtful). Each item was checked against the runs, Kafka's source or the cited page before it was applied. Main line 6,867 to 7,016 words.

- Section 4's silences are now explained from the logs. Kafka's timer counts from the consumer's last sign of life (a heartbeat, or a saved offset in the classic protocol: `OffsetMetadataManager` in Kafka 4.1.0), and the surviving consumers learn of the rebalance at their next heartbeat, every 3 s. In all nine runs without a fixed name the takeover came 22, 10 or 7 heartbeat steps after the group settled (`takeover_after_settling_s`, added to `runs/l8_group.json` from the same logs and to `l8_runs.py`). The earlier text's "45 s plus 1 s to deal the partitions out" was wrong, and a clean stop can cost up to 3 s, not always 1.0 s.
- "What to set" is now the section's end: three settings, each with how, what it buys and what it risks. The 45 s default: KIP-735 and the Kafka 3.0 upgrade notes.
- Section 5 explains `produce`, `on_delivery`, `flush` and both forms of `ON CONFLICT` before the code. 1,214 = 1,060 events + 154 handled again after the usage service's own crashes (1,214 counted in its log; it read 1,224, because the 10 crashes inside the transaction undid their count). Why the relay may wait inside a transaction: an aside.
- Two-phase commit: Kafka 4.1.0's client has the setting `transaction.two.phase.commit.enable`, but `KafkaProducer` has no `prepareTransaction` in 4.3.0, 4.4.0 or trunk (trunk has `initTransactions(boolean keepPreparedTxn)`); KIP-939 is accepted.
- Quotations fetched again: RabbitMQ (3), NServiceBus, Oban, GitHub (2), Stripe, Fowler (2) and Azure stand. River's wording had changed and is updated; MassTransit's page has moved and its link is updated.
- Moved into closed asides: the copies behind `acks=all` (section 3), the workflow engine (section 6).
- `l8_printed.py` was run again on the final code blocks (relay, repeat, consumer, saga, two workers): 30 messages, 40 events, 30 counted.

## Final polish (2026-12-22)

Round 2: opening 5, sections 1 to 3 5, sections 4 to 6 4, section 7 5, summary 5; the expert found 3 small errors and 3 doubtful points, all corrected.

- Section 5: the relay's code is shown in three pieces and the consumer's in two, each beside its explanation. The code itself is unchanged (the joined pieces equal the earlier blocks, compared by script), so `l8_printed.py`, which now joins them, was not run again.
- Section 4: what a fixed name is, in the main line; why a planned join pauses a partition about 3 s (`runs/l8_join.json`: given up at 5.95 s, handed out at 8.96 s); an aside on the 7-day life of saved offsets (`offsets.retention.minutes`) and `auto.offset.reset`.
- Section 6: the payments service's own dual write with the card company, closed by the provider's idempotency key; calling first and storing after matters, because the other order would let a crash skip the charge. This is not in the runs: their charge is only a row.
- Section 7: this app does not need Kafka. Saving after every event moved to an aside in section 5.
- Main line 7,016 to 7,015 words.

The expert check of this polish (review/2026-12-22_expert_final.md) found two errors, both fixed by the lead: a real charge must look for its stored row first (a key reused after it expired would charge twice), and two services behind one outbox need a relay loop each.
