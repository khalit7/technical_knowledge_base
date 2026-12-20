# World build progress (setup agent, brief ../course_ops/world_brief.txt)

Resume from the first step not marked done. Big artefacts live in ~/kb_data/swe/world_big; the venv in ~/kb_data/swe/venv.

| Step | State | Notes |
|---|---|---|
| 1. The app (app/) | done (tests pass: 14 unit, 10 integration) | versions as folders: v1_memory, v2_postgres, v3 (package chatapp, the app from lesson 3 on) |
| 2. The model stub | done; guest check done (runs/guest.json: stub shape matches Qwen2.5-0.5B on CPU) | |
| 3. Compose stacks | done: base, cache, faults, observe, replica, kafka, etcd; stack.sh; all used by the runs | |
| 4. Harness and canonical runs (a) to (h) | done, all eight plus the guest (kafka finished 14:50) | each r_*.py takes the docker lock itself |
| 5. README.md | done | |
| 6. numbers.json, published.json, check_world.py | done | |
| 7. world_draw.js, demo.html, check_draw.mjs | done: 214 checks pass, screenshots looked at (narrow system diagram reworked to a trunk layout) | |

## Log
- 13:12 knee.json done (httpx client). 13:2x found httpx's pool slows with many requests in flight (60 concurrent: +144 ms); the generator moved to aiohttp, the stampede to a raw simultaneous burst (world.burst). knee and cache rerun queued (log ~/kb_data/swe/world_big/run_rerun.log); replica fixed (pg_lsn parameter as text) and rerun queued (run_replica.log); faults, observe, kafka, etcd, guest in run_all.log.
- 14:28 replica, knee, cache rerun and fine; Kafka smoke found two harness bugs (AdminClient garbage-collected; a consumer dying on a commit refused during a cooperative rebalance), both fixed; the full Kafka run started 14:28.
- 14:57 replica rerun once more (the sync block now timed from before `docker unpause`); burst race numbers left out of numbers.json; README corrected (M/D/1 wording, Kafka fencing marked as our reading, harness notes and pitfalls). check_world.py: 425 checks, 0 mismatches. Figures rechecked at 390 and 1400 px. Final sweep: no containers, volumes, networks or listeners left; docker lock free. **World complete.**
