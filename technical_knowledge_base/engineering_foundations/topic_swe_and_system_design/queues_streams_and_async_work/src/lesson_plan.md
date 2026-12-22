# Lesson 7 plan: Slow work: queues, workers and delivery guarantees

Course plan row 7 (`../../src/course.md`). Question: what do you do with work that takes longer than a user will wait?
Slogan: "Accept fast, work later, and make doing it twice harmless."
Prerequisites: lesson 6 (capacity plan), lesson 2 (transactions, FOR UPDATE, the pool rule), lesson 5 (utilisation, Little's law), lesson 1 (graceful shutdown, 30 s drain).
Next: lesson 8, Streams and events (Kafka, the outbox, sagas); the event half of the old page waits in Advanced A10.

## Opening
- Last lessons: 5 (waiting grows faster than load; Little's law), 6 (measure from the arrival; the capacity plan: 222 messages/s at the busy hour, 8 copies, 30 GPUs).
- What they could not handle: every request so far ends within seconds. A new feature, a long report: the model writes 4,096 tokens, 35.1 ms + 4,095 x 9.73 ms = 39.9 s.
- The puzzle, measured (run inline): asked inside a request, then the app stopped 5 s in as a deploy does: after 35.3 s the client gets a 500, the credit is spent, no reply is stored, in 3 of 3 repeats.
- Core ideas: 1 the job queue; 2 SKIP LOCKED; 3 delivery guarantees (at-most-once, at-least-once; leases); 4 idempotency keys; 5 retries with backoff and jitter, and dead-letter queues; 6 backpressure and the age of the oldest job.

## Sections (question / worked instance / plain statement / formula or code / wrong idea / check / recap)
1. The job queue: how can a request answer at once when the work takes 40 s? Enqueue = one INSERT (run inline: p50 measured); 202 Accepted with the job id; a worker process does the work. Wrong idea: a background task in the same process (dies with the process; lesson 1's 30 s drain). Figure: the request path against the job path (static timeline). At scale: Solid Queue (Rails 8 default) and River use a Postgres table. Recap.
2. SKIP LOCKED: how do several workers take jobs from one table without taking the same one, and without waiting? Run claim: held lock with FOR UPDATE stays at about 8.4 jobs/s whatever the workers; SKIP LOCKED scales with workers. Then the lease form (lesson 2's rule: no connection held through slow work). Code: the claim statement. Wrong idea: SELECT then UPDATE (lesson 2's lost update). Figure: throughput against workers, four lines. Interview box.
3. Delivery guarantees: what happens to a job when its worker dies mid-job? Run crash: at-most-once loses about 50 of 1,000; at-least-once repeats about 52; formula N p and N p / (1 - p) in a "Why" aside. Leases bring a dead worker's job back. Run lease: a lease shorter than the job repeats work with no crash at all; a heartbeat removes it. Wrong idea: "the queue promises exactly once". Check. At scale: SQS (at-least-once, 30 s visibility timeout).
4. Idempotency keys: how do you make the repeat harmless? Run crash with the key: exactly 1,000 credits and 1,000 replies; the replays equal the crashes. The app's code (claim the key in the same transaction as the spend; store the response; release on failure). Stripe's scheme (24 h, 255 characters, replay including 500s; the app differs: it releases the key when the model fails). Wrong idea: a new key per attempt. Other ways in an aside. Interview: "never charge twice".
5. Retries with backoff and jitter, and dead-letter queues: when should a failed job run again, and when should it stop? Run retry: a 10 s outage under 200 jobs: at once, backoff, full jitter: attempts, dead jobs, finish time; poison jobs dead at once. Formula: delay = random(0, min(cap, base x 2^(n-1))). Lesson 11 owns retries on the request path. At scale: AWS (Brooker 2015), Stripe's blog (2017).
6. Backpressure and the age of the oldest job: what happens when jobs arrive faster than workers finish, and what do you watch? Run backlog: burst, slow model, bounded queue; drain time = backlog / (capacity - arrival rate); Little's law: wait = depth / throughput, so depth alone misleads when throughput falls; age is what users feel. Sizing: workers busy = rate x time per job (extends lesson 6's plan with an assumed share of long reports). Scale and alert on age. At scale: SQS ApproximateAgeOfOldestMessage; Yanacek's backlog post.

## Summary, still broken, growing diagram
- Summary table of six ideas, the puzzle answered, terms. Still broken: the job row sits in the app's own database; when another service must learn of an event (search, analytics, a second team), lesson 8.
- Diagram: blocks db, queue (new), model; wall on the queue: "work slower than a user waits".

## Advanced
A1 run details; A2 the earlier opening; A3 delivery depth; A4 backpressure depth; A5 job queues, workflows, cron; A6 worked example (nightly batch); A7 reference; A8 idempotency keys in depth; A9 the earlier laptop runs; A10 lesson 8's material.

## Terms and symbols (where defined)
job, job queue, worker, producer (s1); 202 Accepted (s1); enqueue (s1); row lock, FOR UPDATE (s2, from lesson 2); SKIP LOCKED (s2); claim (s2); lease, lease_until (s2); ack (s3); at-most-once, at-least-once, exactly-once, effectively-once (s3); crash injection (s3); heartbeat (s3); idempotent, idempotency key, replay (s4); retry, transient and permanent error, exponential backoff, jitter, base, cap, max attempts, dead-letter queue, poison job (s5); backlog, depth, capacity of the workers, age of the oldest job, drain time, backpressure, bounded queue (s6). Symbols: N (jobs), p (crash probability) in s3's aside only; lambda, S, rho recalled from lesson 5 in s6.
