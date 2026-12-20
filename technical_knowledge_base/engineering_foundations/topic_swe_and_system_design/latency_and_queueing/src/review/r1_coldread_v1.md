# Cold read, lesson 5 (Queueing: why a busy server slows down), text v1

Reader: an ML engineer who knows lessons 0 to 4 only as their plan rows say, and no queueing theory, load testing, SLOs or balancing.

## Opening: "Where we are", the question, the table, the setup, "The app as this lesson runs it"

1. **LOST AT** (main line): "The work per request is the same in every row of the table (the same 4 ms knob, about 4.4 ms of the core's time in all)". "The 4 ms knob" is used before it is explained: burn_ms comes only in the setup paragraph under the table. Also "50% busy" is used before section 2 defines busy. That one is intuitive enough to pass.
2. **UNEXPLAINED**:
   - "the 4 ms knob" (explained only after the table)
   - "version v3, the image swe-world-app:1" (my lessons say the app went into a container, but nothing about versions)
   - "pinned CPU core (core 14, nothing else on it)": what pinning is, and why it matters
   - "burn_ms=4 ... so the app answers one read at a time": lesson 1 taught that the event loop switches to another request while one waits on the database, so why one at a time?
   - "the course's own load generator"
   - "after 3 s of warm-up"
   - "run (b)" (so there is a run (a)?)
   - "each read's time is counted from the moment it was due to arrive": why? The reason only comes at the very end (coordinated omission).
   - "the three repeats differ by 40 to 66% of the median"
   - "lesson 2, The database behind a service (...; being built)": an odd note for a lesson I have read
   - figure: "this lesson's wall" (fine from lesson 0); the model stub is defined in place.
3. **EXPLAIN BACK**: Until now every number was measured with one user. Here each read of the app costs about 4.4 ms of one core, and reads arrive at random at a chosen rate. The work per read never changes, yet the slow reads get much slower than the load grows: p99 22.0 ms at 50% busy, 48.7 at 80%, 131.6 at 90%, 303.4 at 95%. The lesson asks why 80% busy feels so much slower than 50%, and promises six ideas: percentiles, utilisation, queueing delay and the knee, arrival variability, Little's law and pooling.
4. **QUESTIONS**:
   - "so the app answers one read at a time": with an async event loop, doesn't another read's Python run while this one waits on Postgres? Is the 4.4 ms then core time only, and the database time free?
   - "each read's time is counted from the moment it was due to arrive": as opposed to what? When would that differ from when it was sent?
   - "at 80% and above the three repeats differ by 40 to 66% of the median, so read them as rough": if the numbers are that loose, how far can I trust the 2.2 and 2.7 ratios the question rests on?
5. **MISCONCEPTION**: That the slowdown comes from the reads doing more work at high load (contention, a slower database), not from waiting. The opening says the work is the same but does not yet say where the extra time goes.
6. **FOLLOW**: 4. The question is clear and gripping. The setup paragraph is dense with infrastructure detail (image tag, core number, Postgres version, run letter, repeats) that a newcomer has to wade through before anything is taught.

## 1. Percentiles: what does "how fast" mean?

1. **LOST AT**: None in the main line. The AT SCALE box stops on "for one random leaf server to answer ... for all leaves to answer": what a leaf server is, and what fan-out to leaves means, is never said.
2. **UNEXPLAINED**:
   - "which keeps its core about 70% busy" (forward reference, flagged as such)
   - "leaf server", "fanned out to 100 of them" (AT SCALE)
   - "Prometheus, OpenTelemetry and HdrHistogram" (closed aside, pointed to lesson 12)
   - "error budget" (pointed to lesson 11)
   - "where the user waits, not inside one server" (interview box: why the difference matters is not said)
   - figure: the widget's "Requests per user: 20" with its two probability choices is clear enough.
3. **EXPLAIN BACK**: Latency is the time from a request's arrival to its answer. Because it varies, it is described by percentiles: pN is the time N% of requests beat, so the p50 is the median and the p99 leaves 1 in 100 slower. In one run of 4,740 reads with identical work, latencies spread from 4.5 to 72.6 ms; the p50 was 8.7 ms, the mean 10.9 ms and the p99 36.4 ms, so the mean hides the tail. A user making n independent requests meets at least one slower than the p99 with probability 1 − 0.99^n (63% at n = 100), so targets (SLOs on an SLI) are written as percentiles. A p99 needs thousands of samples.
4. **QUESTIONS**:
   - "Every read was given the same work ... yet their latencies spread from 4.5 ms to 72.6 ms." Why? The page holds the answer back for two sections. A one-line hint here (they were waiting) would stop me guessing noise or garbage collection.
   - "usually the p50 for the typical case and the p99 or p99.9 for the slow end": how does a team choose between p99 and p99.9?
   - "slow requests often come in clusters ... so they land on fewer users than the formula says": is 1 − 0.99^n then an upper bound I can plan with, or just a rough guide?
5. **MISCONCEPTION**: That the spread among identical reads is measurement noise, or the database being sometimes slow. The cause (queueing) is not named until section 3.
6. **FOLLOW**: 5.

## 2. Utilisation: how busy is the server?

1. **LOST AT** (main line): "Plan with 4.19 ms and a rate "for 95%" (0.95 ÷ 4.19 ms = 226.9 reads/s) actually keeps the core 99.7% busy". The sentence is hard to parse: "plan with X and a rate Y actually keeps" reads like an instruction until the verb arrives. "uvicorn" is unknown, and the Server-Timing header is credited to lesson 0, which my summary of lesson 0 does not mention.
2. **UNEXPLAINED**:
   - "uvicorn"
   - "the Server-Timing header from lesson 0"
   - "dashboard"
   - "eight users": why eight, and would one be enough?
   - "k6", "spread 0.5%" (sources only)
   - figure: "hatched is waiting for the core, solid is service" is explained. Good.
3. **EXPLAIN BACK**: Utilisation ρ is the share of time a resource is busy, and for one server ρ = λ × S: arrival rate times service time, waiting excluded. S is measured by saturating the app with a closed loop of users who each send again as soon as an answer comes. The app then finishes 227.7 reads a second (its capacity, 1 ÷ S), so S = 4.39 ms, and 182.1 reads a second make it 80% busy. Throughput equals the arrival rate until capacity, then stops rising; at 100% the line never settles. The app's own timer misses 0.2 ms per read, so planning from it overloads the server.
4. **QUESTIONS**:
   - "with no spare time at all, the line of waiting reads never settles": if the core can finish exactly as many reads as arrive, why doesn't it keep up?
   - "For one server, ρ = λ × S": what counts as "one server" for an async app: the core, the process, the event loop? Would two uvicorn workers on two cores be one server or two? (Section 6 answers part of this later.)
   - "The saturated measurement says 4.39 ms": does S itself change with load (cache effects, the framework's overhead under a backlog), or is it fixed?
5. **MISCONCEPTION**: The page's own "Tempting, but wrong" box names it well: 20% spare means nearly as fast. A second risk: treating λ × S as the latency, or confusing S (core time) with the latency of one read alone.
6. **FOLLOW**: 5 (the one awkward sentence aside).

## 3. Queueing delay and the knee: why does waiting grow faster than load?

1. **LOST AT** (main line, figure step list): "Theory for constant work, M/D/1. The dashed line is the p99 that queueing theory predicts for this server (below)". M/D/1, M/M/1 and "queueing theory predicts" appear before any theory or notation. Kendall's notation comes four paragraphs later, and how a p99 is "predicted" for M/D/1 (by simulation) is only in a closed aside. I have to take two dashed lines on faith while reading the figure.
2. **UNEXPLAINED**:
   - "M/D/1", "M/M/1" (used before "The names of the models")
   - "plus, on the app, a fixed 0.45 ms of network and framework time at the client": how is this different from the 0.2 ms of framework time that section 2 put inside S? Two framework overheads, one inside the service and one outside, with no word on which is which.
   - "a GPU batch slot"
   - "exponential spread"
   - "Poisson arrivals, section 4" (forward)
   - "memoryless" (defined only in the closed aside)
   - "simulating two million arrivals" (aside)
   - "Pollaczek-Khinchine", "Advanced, A1" (aside)
   - "fleet usage load shedder", "503" (AT SCALE)
   - "Random arrivals see the server as it is on average over time" (stated without reason inside the derivation aside)
3. **EXPLAIN BACK**: A request's latency is its wait in the queue plus its service time (plus a fixed 0.45 ms). Measured from 30% to 95% busy, the p50 rises slowly and the p99 roughly doubles from 50% to 80%, then grows 2.7 times to 90%: the knee lies between 80% and 90%. The reason is that random arrivals sometimes clump faster than the server works, and a line is cleared only with spare time, the fraction 1 − ρ, which shrinks fast near 100%. For constant work and random arrivals the mean wait is ρ ÷ (1 − ρ) × S ÷ 2 (M/D/1); if the work varies exponentially it doubles (M/M/1, W = S ÷ (1 − ρ), p99 = 4.6 W). Kendall's notation names a queue by arrivals / work / number of servers.
4. **QUESTIONS**:
   - "The factor ρ ÷ (1 − ρ) is the whole story of the knee": the factor is for the mean wait, but the knee was defined on the p99. From 50% to 80% the factor grows 4 times while the measured p99 grew only 2.2 times; from 80% to 90% the factor grows 2.25 times and the p99 2.7 times. How does the mean's factor map onto the p99? (The Check aside says "the same order", but the main line claims more.) The summary's "puzzle, answered" table repeats this mismatch: it answers a 2.2-times rise with a 1-to-4 factor.
   - "the knee lies between 80% and 90%": is that a property of this app, of every single-server system, or of the percentile I chose? Would the p99.9's knee sit further left?
   - "M/M/1 ... about twice the constant-work line": why exactly twice? The reason (R = S against S ÷ 2) is in an aside, which counts, but the main line states "twice" bare.
5. **MISCONCEPTION**: That "keep servers below 80%" is a universal rule, because the knee sits between 80% and 90% here. Section 4 (variability) and section 6 (pools) move it, but a reader stopping here leaves with a fixed number.
6. **FOLLOW**: 3. Each step is defined somewhere, but the order makes the main line hard: theory lines before the theory, the formula before the notation, two overheads (0.2 ms and 0.45 ms) to reconcile. This is the densest section of the page.

## 4. Arrival variability: why do random arrivals queue and even ones barely do?

1. **LOST AT** (main line): "The cures follow: put the slow kind of request in its own pool, cap request sizes, or batch small requests together." How batching small requests lowers variability is not said. And "its own pool" seems to contradict section 6's "splitting a pool costs capacity", though section 6 is still ahead at this point. I have to guess.
2. **UNEXPLAINED**:
   - "the median of an exponential gap is 0.69 times its mean" (ln 2, not shown; most ML engineers will accept it)
   - "batch small requests together"
   - "two levers of the same size": what does "the same size" mean?
   - "load test" (used as known; load testing is lesson 6)
   - "retry storm (lesson 11)"
   - "heavy-traffic approximation", "Allen-Cunneen", "A2" (aside)
   - "(the engineering blog's post, read through a copy of it)": an odd aside for a reader
   - figure: clear.
3. **EXPLAIN BACK**: Poisson arrivals are independent, with exponential gaps (many short, a few long); even arrivals have identical gaps. The spread of gaps or service times is measured by c, the standard deviation over the mean. Fed evenly, the app's p50 stayed at 5.2 ms up to 95% and its p99 rose only to 26.1 ms, because an even gap at 90% (4.88 ms) is longer than a read's service; random gaps are often much shorter and start lines. Kingman's formula multiplies the utilisation term by (c_a^2 + c_s^2) ÷ 2, so arrival and work variability matter as much as load. Real traffic is at least as bursty as Poisson, so a load test with even gaps hides the knee.
4. **QUESTIONS**:
   - "Many users acting independently produce arrivals close to Poisson over short windows": why does independence of users give exponential gaps?
   - "put the slow kind of request in its own pool": does that not split the pool, which section 6 says costs capacity? When is the split worth it?
   - "Utilisation and variability are two levers of the same size": same size in what sense? Halving c_s^2 + c_a^2 is not the same as halving ρ.
5. **MISCONCEPTION**: That smoothing arrivals is a practical cure: "make the clients send evenly". The page says even arrivals are a test artefact, but it does not say whether a server can make its own input even (by queueing it), which would just move the wait.
6. **FOLLOW**: 4.

## 5. Little's law: how many requests are inside?

1. **LOST AT** (main line): "In the course world's saturated test (run (a), a closed loop), 64 users kept the app at 3,712 reads a second with a mean latency of 17.2 ms". Section 2 just taught that the app's capacity is 227.7 reads a second. 3,712 is sixteen times that, and run (a)'s setup (knob off? how many cores or workers?) is never given. It reads like a contradiction until I guess that run (a) had no 4 ms knob, and even then lesson 0's 0.44 ms per read gives about 2,270 a second on one core, not 3,712.
2. **UNEXPLAINED**:
   - "run (a)" and its setup
   - "first-token delay"
   - "the app's message path therefore uses two short transactions ... (lesson 0)" (not in my lesson 0 summary, but self-explanatory)
   - "and more at peaks": how much more?
   - "load balancer" (interview box; not yet taught)
   - "gauge stub_streams_in_flight" (sources)
   - "Advanced A9"
   - figure: "the repeat whose mean is the median" is fine.
3. **EXPLAIN BACK**: In any stable system, the average number of requests inside equals the arrival rate times the average time each stays: L = λ × W. It needs no assumption about arrivals or the spread of times. The app's streaming replies take 2.52 s, so 10.1 messages a second keep about 25.6 replies open, exactly what the stub counted, and doubling the rate doubles the count. The law sizes anything a request holds (connections, workers, streams) and checks load tests: throughput times latency must equal concurrency. That is also why the app never holds a database connection across the model call: at 1,000 messages a second it would need about 2,500 connections against Postgres's 100.
4. **QUESTIONS**:
   - "Doubling the rate doubles the streams open at once, because each reply still holds its stream for 2.52 s": on a real model server, do more simultaneous streams not slow every reply down, so W grows with λ and L grows faster than linearly? Is the stub's fixed timing hiding that?
   - "is needed L = λ × W times over, on average, and more at peaks": how much more? Can I get a p99 of L from anything taught here?
   - "the core is serving one of them 80% of the time, and the rest are waiting": does the 14.7 ms include the 0.45 ms outside the app? If so, the "inside the app" count is slightly smaller. Which boundary does W belong to?
5. **MISCONCEPTION**: Sizing a pool or a connection limit to the average L. The page says "more at peaks" but gives no way to size for them, so a newcomer will provision exactly λ × W.
6. **FOLLOW**: 4 (5 without the run (a) puzzle).

## 6. Pooling: why does one line for many servers beat a line per server?

1. **LOST AT** (main line): "mean wait, M/M/c: W_q = P(wait) × S ÷ (c(1 − ρ))". Neither this formula nor Erlang C's 59.6% gets a reason or a derivation on the page, and no aside covers them. They use M/M (variable work) right after measuring an app that the page said is M/D (constant work), with no word on why the model switches. Close behind: "random or round-robin assignment builds separate lines", where round-robin is never defined.
2. **UNEXPLAINED**:
   - "Erlang C" (named, its formula not shown, pointed to Advanced)
   - "W_q = P(wait) × S ÷ (c(1 − ρ))"
   - "round-robin"
   - "the copy with the fewest outstanding requests comes close to one shared line": why only close?
   - "M/D/c", "M/D/4"
   - "Advanced A2, A3, A7"
   - "cell", "batch work" (Borg box; for an ML reader "batch" first means a minibatch)
   - "tenant", "per-tenant limits" (interview box)
   - figure: the solid lines have five points (split 21.3, 31.8, 48.4, 70.0, 111.0 ms; shared 9.7, 13.1, ...), but the table has four rates; the rate behind 31.8 and 13.1 is not given. "across: that rate as a share of the split capacity, 914 reads/s" also differs from the table's two busy columns.
3. **EXPLAIN BACK**: Pooling means several servers share one line, so a request waits only when all are busy. Four copies of the app were fed either at random, each copy with its own line, or from one shared line held by the generator. At 694 reads a second the shared p99 was 18.3 ms against 48.4 ms split, even though the shared copies were slightly busier (the shared mode pays a 0.23 ms round trip per read). Each split copy is just section 3's single server again. With a shared line, the chance of waiting and the mean wait fall sharply (M/M/4 at 80%: 0.75S against 4S), so big pools can run hotter, and splitting a pool per customer or feature costs machines.
4. **QUESTIONS**:
   - "Which world you live in is chosen by whatever spreads the requests": in a real deployment, who holds the shared line? Here it was the load generator. Is it the load balancer, and does a balancer add its own round trip?
   - "Splitting a pool costs capacity": how does this square with section 4's cure, "put the slow kind of request in its own pool"? When does isolation beat pooling on latency, not only on fairness?
   - "four servers sharing one line (Erlang C, M/M/4) 59.6%": 60% of arrivals still wait, yet the mean wait falls more than five times. Why does the wait shrink so much more than the chance of waiting? (The c(1 − ρ) term holds the answer, but the page does not read it out.)
5. **MISCONCEPTION**: That any balancer in front of several copies gives the pooled result. The page says random and round-robin do not, in one sentence that uses an undefined term, so the newcomer is likely to assume "put a load balancer in front" equals "one shared line".
6. **FOLLOW**: 4. The measured story is clear and convincing. The formulas and the split-against-shared capacity bookkeeping (914 against 868, busy 76% / 80%) add a layer the newcomer must hold.

## Summary for later, the puzzle table, the glossary, "What is still broken"

- The summary is clear and matches the sections.
- One flaw: the puzzle table answers "p99 22.0 ms at 50%, 48.7 ms at 80%" with "the factor is 1 at 50%, 4 at 80%". A careful reader sees that the factor quadrupled while the p99 only doubled, and is left unsure what the factor predicts.
- "coordinated omission" is defined in passing and handed to lesson 6. Good.
- FOLLOW: 5.

## The three places most likely to make a newcomer give up

1. **Section 3's figure step list.** Two theory lines (M/D/1, M/M/1) with numbers arrive before any queueing theory or Kendall's notation. Then come a formula, the notation, the M/M/1 closed forms and a 0.45 ms offset that does not match section 2's 0.2 ms, all in one stretch of the main line.
2. **Section 6's second half.** The model switches from M/D to M/M/c, with Erlang C and a W_q formula given without reason. Round-robin is undefined. The split and shared capacity bookkeeping (914 against 868, two busy columns, a figure with a fifth point not in the table) piles up.
3. **The opening's setup paragraph** (with section 5's run (a) as a smaller instance of the same problem). Infrastructure detail (image tag, core 14, Postgres version, run (b), repeats, "due to arrive" timing) comes before anything is taught. Later, run (a)'s 3,712 reads a second seems to contradict the 227.7 capacity just learned, because its setup is never given.

## The single change that would help most

In section 3, put "Why the wait explodes" and "The names of the models" (Kendall's notation, with one sentence on how the theory lines were computed) before the figure's step list. The reader then meets the dashed M/D/1 and M/M/1 lines already knowing what they are and why the wait follows ρ ÷ (1 − ρ). Say in one sentence that this factor sets the mean wait, and that the p99 follows it only roughly.
