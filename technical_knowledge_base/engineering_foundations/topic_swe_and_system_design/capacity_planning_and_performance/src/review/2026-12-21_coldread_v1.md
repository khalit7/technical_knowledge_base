# Cold read, lesson 6 (Capacity planning and performance), text v1

Reader: an ML engineer who knows only the summaries of lessons 0 to 5 (and the Protocols HTTP page's summary), nothing else about backends.

## Opening (Where we are; This lesson's question; the setup; core ideas)

1. LOST AT: "The setup (run co, section 1 gives the details): the app v3 on one CPU core reserved for it, Postgres 17 on two others, the 4 ms of work set by the app's lab knob burn_ms=4 (lesson 5's setting), each load test pinned to other cores; 60 s after 3 s of warm-up; the stall made by one extra read with burn_ms=1500 at 7.5, 22.5, 37.5 and 52.5 s, left out of the statistics." (main line). Several things at once that I must guess: what "app v3" is (a version of the app? I never heard of v1 or v2), what "pinned" means, why warm-up is needed, and above all why the stall reads are "left out of the statistics". The lesson's topic is a test that leaves bad moments out, and the setup itself leaves something out: I was not sure whether that was the same thing (it is not, but the page never says so). Earlier, a smaller snag: the first paragraph says each read is given "about 4.4 ms of work", the question says "4 ms of busy work"; which is it? (The 0.4 ms every read costs on top only appears in section 4's formula.)
2. UNEXPLAINED: "app v3"; "pinned to other cores"; "warm-up"; "lab knob" (I can guess it is a query parameter from the code block in section 2, but not yet); "4.4 ms" against "4 ms"; "when it is due" in the first table row (what makes a read due? the ten users' 0.1 s pacing is only given in section 1); "open loops" in the You need list (lesson 5's summary defines the closed loop; "open" I infer as its opposite); "Redis" in the first figure is glossed, fine.
3. EXPLAIN BACK: The app from lessons 1 to 4, loaded in lesson 5, is now asked how much traffic it can really take. The lesson sets up one minute of 100 reads a second at an app that stalls for 1.5 s four times, and two load tests of that minute report p99s of 51.9 ms and 1,469 ms, a factor of 28. The lesson promises to say which is right, how much a copy can carry, what limits it, how to spread reads over copies, what a cache does, how to size for the busiest hour, and how to write a plan with headroom, spares and cost.
4. QUESTIONS:
   - "Lesson 5's load generator was built to be honest": honest about what? Was lesson 5's knee wrong if most tools are not?
   - "the stall made by one extra read ... left out of the statistics": why leave the stall reads out, and is that not itself an omission?
   - "how many machines to buy": is this about app copies only, or also the database and the model, which lesson 0 said is 99.6% of a reply's time?
5. MISCONCEPTION: That the closed-loop test's p99 is wrong because it "leaves out the stall reads", i.e. confusing the deliberate exclusion of the four stall reads with the omission the lesson is about.
6. FOLLOW: 4

## The app as this lesson starts it (figure)

1. LOST AT: None.
2. UNEXPLAINED: "the orange mark" is fine; nothing else.
3. EXPLAIN BACK: The figure is lesson 0's drawing of the app's blocks, with this lesson's wall marked: nobody knows how much traffic the app can take, and the obvious test answers wrongly. Sections 4 and 5 will add copies behind a load balancer, which picks a copy for each request, and a Redis cache, an in-memory store of answers.
4. QUESTIONS: "the obvious test gives the wrong answer": which test is "the obvious" one, the ten users?
5. MISCONCEPTION: None likely.
6. FOLLOW: 5

## 1 Coordinated omission

1. LOST AT: Main line mostly follows. First hesitation: the five-row table's "Each read timed from" column: "its send" for k6 constant-arrival-rate, marked "open", sits next to the open generator's "its scheduled arrival", and only two paragraphs later do I learn these are the same while k6 has a free user. Before that, the row looks like a contradiction (open but timed from the send). Also "Ten users, each due every 0.1 s ... who send late when an answer came back late": I had to work out that 10 users every 0.1 s is the 100 a second.
2. UNEXPLAINED: "garbage-collection pause", "slow disk flush" (examples only, guessable); "paced" / "ten paced users" (how k6 paces a VU, e.g. a sleep, is never said); "iterations" in "dropped_iterations" (glossed as "starts it skipped", fine); "11.1% of all reads take more than 0.5 s" against the formula's "10%" (the "line left behind" clause explains it, fine). Asides: "HdrHistogram", "wrk2", "SMT sibling", "image swe-world-app:1", "model stub", "send lag", "http_req_duration". At scale box: "the original wrk" (presumably a load tool).
3. EXPLAIN BACK: Coordinated omission is a load test sending less while the server is slow, so the requests that would have waited through the slow moment are not sent then, or are timed from their late send. Ten closed-loop users each have at most one read stuck in a 1.5 s stall, so only 40 reads a minute are slow, fewer than the 60 the p99 looks at, and the p99 is 51.9 ms; real users at 100 a second would have sent 150 reads into each stall, 10% of all reads, so an honest p99 is stall-sized (1,469 ms open). The fix is in the timing: timing the same closed reads from when they were due gives 1,421 ms, and k6's constant-arrival-rate executor sends on schedule as long as it has free virtual users. Pacing does not help, because a stuck user cannot send.
4. QUESTIONS:
   - "Real users do not wait for each other": but each chat user does wait for their own answer before typing the next message. Is real traffic then a mix of open (many users) and closed (each user), and when is a closed test the right model?
   - "the p99 lands near the stall's own length": with stalls only 10% of the time, is the p99 the right number to report at all, or should one look at the share of reads above some threshold (the 11.1%)?
   - "Ordinary load-testing tools do not all work that way" (opening): which of the common tools are open by default, and how do I check a tool I am handed?
5. MISCONCEPTION: That the problem is the tool (switch from our script to k6 and it is fixed), when k6's default paced users show the same error; the page says it, but the table's mix of tools and rows makes "use k6" the easy wrong takeaway. Second: that more users fixes it (the check aside covers this).
6. FOLLOW: 4

## 2 Load testing and usable capacity

1. LOST AT: "Little's law checks the run: at 90%, 205.0 reads a second × a mean of 6.7 ms = 1.4 reads in flight on average" (main line): the table gives p50 and p99, not the mean, so 6.7 ms appears from nowhere and I cannot check the check. Also "First, eight closed-loop users find the maximum" right after section 1 condemned closed loops: I had to guess that a closed loop is fine for measuring the maximum (throughput when saturated) and only lies about latency; the page never says so.
2. UNEXPLAINED: "a mean of 6.7 ms"; "iterations" ("k6's open executor starts its iterations evenly spaced"); in the code block "__ENV.RATE", "timeUnit", "maxVUs: 2000", "BASE", "auth(c)", "?burn_ms=4" as a query parameter (lesson 1 taught query parameters, fine); the 110% row: 456 VUs in use and 257 dropped although the code allows maxVUs 2000: why did k6 drop starts if it could have made more users?
3. EXPLAIN BACK: A step test raises the offered rate in held steps; usable capacity is the highest rate that still meets the latency target, unlike maximum throughput. k6 found one copy's maximum at 228.2 reads a second and, with evenly spaced starts, the p99 stayed under 50 ms up to 95%; at 100% and 110% achieved stops at the maximum, virtual users pile up and latency jumps to seconds. Because k6's arrivals are evenly spaced and real ones are random, this overstates usable capacity: lesson 5's random arrivals crossed 50 ms just above 80%, so the copy's usable capacity is about 182 reads a second.
4. QUESTIONS:
   - "First, eight closed-loop users find the maximum": why is a closed loop acceptable here after section 1?
   - "k6's open executor starts its iterations evenly spaced": can k6 send random arrivals at all? If not, how does one get the honest curve with a standard tool?
   - "dropped 257" with "maxVUs: 2000": why did it drop starts before reaching its limit of users?
5. MISCONCEPTION: That usable capacity is a property of the server ("this copy can take 217"), when it depends on the target and on the arrival pattern of the test; the later table in section 7 reinforces the wrong reading by listing 217.
6. FOLLOW: 4

## 3 Profiling and flame graphs

1. LOST AT: "Reading it from the bottom: almost every sample is inside uvicorn's request handler (the web server, lesson 1), then a stack of Starlette and FastAPI layers (the framework: error handling, routing, middleware), and only then the app's own handler" (main line). Lesson 1's summary names FastAPI and AnyIO, never uvicorn or Starlette, so I do not know why there is a web server separate from the framework, or why there are two framework names; "middleware" is new. The rest of the paragraph adds four more function names (solve_dependencies, serialize_response, jsonable_encoder) at once.
2. UNEXPLAINED: "uvicorn", "Starlette" and how they relate to FastAPI; "middleware"; "make it safe to encode" (safe from what?); "the widest plateau of code the app chose" (what does "chose" mean?); "on fresh stacks" in the same section where "stack" means a call stack (here it means the containers, I think); "socket", "select" (the event loop waiting for any socket); "tracing" (lesson 12) against the aside's "tracing profiler" (cProfile): two different things with the same word; how the handler can "return them encoded once by json.dumps" and skip FastAPI's encoder; "257 µs of the core" against lesson 0's 0.44 ms per read: where the difference goes is not said; the 16% removed "(the encoder's walk, Starlette's own JSON rendering and part of building the response)" against the 11% of serialize_response stated earlier. Asides: "ptrace", "CAP_SYS_PTRACE", "privileged container", "SMT".
3. EXPLAIN BACK: A sampling profiler looks at a running program's call stack many times a second and counts what it sees; a flame graph draws each function as a box as wide as its share of samples, with the functions it called on top. On the saturated app, the app's handler is 17% of the core's samples; FastAPI's argument parsing (15%) and JSON encoding (11%) and the web server's parsing and writing take most of the rest. A plateau, a wide box with little on top, is where to look; removing the JSON encoder's walk on a copy gave 16% more reads a second, close to Amdahl's bound of 1.19 times. A CPU profile cannot see waiting: with a 20 ms database wait the app is idle, and which request waits for what is tracing's job.
4. QUESTIONS:
   - "and only then the app's own handler, read_messages, which is 17% of the samples": is FastAPI then a poor choice for throughput, and would another framework, or worker processes, change these shares?
   - "jsonable_encoder, which walks every value of the reply ... to make it safe to encode": if json.dumps gives 16% for free, what does the walk protect against, and what breaks if I skip it on data that is not plain text and numbers?
   - "each read costs about 257 µs of the core" with lesson 0's 0.44 ms: is the rest the Postgres wait, which costs no core? Is that why a copy carries more reads per second than 1 ÷ 0.44 ms?
5. MISCONCEPTION: That the 17% "database call included" means the database's time is in the profile; only the app's own CPU for the call is, the wait is not (the page says waits are invisible, but two paragraphs later). Second: that a wide box at the bottom is the culprit.
6. FOLLOW: 3

## 4 Load balancing

1. LOST AT: "the load generator is the balancer (a client-side balancer counting its own requests in flight per copy, as a sidecar proxy does)" (main line): "sidecar proxy" is unknown, and how a load generator can also be the balancer needs a sentence. Second stop: "The other three copies answer within about 89 ms at the p99": at 160 reads a second each (70% busy), lesson 5 gave a p99 of 33.3 ms at 70%, so why 89 ms?
2. UNEXPLAINED: "sidecar proxy"; "lesson 0's first fix" (lesson 0's summary lists walls and blocks but no "first fix"); "noisy neighbour" (guessable); "its speed would earn it about 11%" (how computed: 81 ÷ (81 + 3 × 228)? not shown); "the 0.4 ms every read costs, lesson 5" (lesson 5's summary gives S = 4.39 ms, so inferable); "20 ms snapshots" in the text and the measurement aside, against "every 40 ms" in the figure caption; "Envoy", "HAProxy", "service mesh" (the aside names Envoy before the At scale box glosses it; "service mesh" is never glossed); "load shedding" (forward reference, fine). Check aside: "12.0% here instead of 25%" in an eight-copy question, where round robin's share is 12.5%, not 25%; the 12.0% and 25% are the four-copy figures.
3. EXPLAIN BACK: A load balancer picks which copy (an identical process of the app) answers each request. Random and round robin are blind; two choices (the less busy of two random copies) and least outstanding (the fewest in flight) look at requests in flight. With equal work round robin is as good as looking and random is three times worse because chance runs pile reads on one copy; with mixed work only the policies that look hold the tail. A copy three times slower, given a quarter of the reads by a blind policy, receives twice what it can serve, its line grows without end, and with thousands open it even serves fewer reads; the looking policies send it about 12% and every read is answered.
4. QUESTIONS:
   - "A balancer cannot build one line, because each request must go to one copy as it arrives": why must it? Could the balancer hold requests in one line and hand each to the next free copy, as lesson 5's pooling suggests?
   - "about 17 a second once thousands were waiting, while its core stayed busy ... where that core time went inside the app was not measured": what is a plausible cause, and is this the usual behaviour of an overloaded server?
   - "it keeps feeding the slow copy its full share": in practice, would a health check take the slow copy out? (Advanced mentions health checks; the main line leaves it open.)
5. MISCONCEPTION: That a slow copy under round robin just makes a quarter of the reads three times slower; the point is that its line grows without bound and reads wait minutes or time out.
6. FOLLOW: 4

## 5 Caching for capacity

1. LOST AT: "after a restart, a failover or a deploy that changes every key it receives all of them, ten times its planned load" (main line): "failover" is unknown. Earlier, smaller: "a cache-aside read looks up the key conv:<id>:recent:20": I guess the 20 is the last 20 messages, but the page has said a conversation holds six.
2. UNEXPLAINED: "key-value server" (guessable as a dict); "recent:20"; "failover"; "the database, the one block that cannot simply be copied" (why not? no reason given); "the pool's 20 connections" in the stampede, where section 4's aside and section 7 give each copy a pool of 10; "Caching's subject" (which lesson or page?); in the aside "CDN" and "invalidation" (glossed as the write deleting the entry, fine).
3. EXPLAIN BACK: A cache keeps copies of slow answers; a hit is answered from it, a miss goes to the database and refills it with a TTL. With hit rate h only (1 − h) of the reads reach the database, so 90% divides its read load by 10, and the mean latency is the weighted sum of hit and miss costs; but the p99 stays at the miss cost until more than 99% of reads hit, because the slowest 1 in 100 are misses. Once the database is sized for the misses, an empty cache is an overload, so warm it and plan for its loss. A stampede (many misses for one key at once) sent 300 queries to Postgres; a Redis lock or single-flight turns that into one.
4. QUESTIONS:
   - "the database, the one block that cannot simply be copied": why can the app be copied and the database not?
   - "4,000 conversations are read one at a time": the run measures latency with no load; does a hit also cost the app copy less core, so the cache raises each copy's capacity too, or only the database's?
   - "with four copies it is up to four queries, and the lock covers them all": then why would anyone use single-flight instead of the lock? And is Redis, one server, the next thing to run out?
5. MISCONCEPTION: That a cache is an optional speed-up that can fail safely back to the database; the page warns against it, but a newcomer's default is that losing a cache only makes things slower.
6. FOLLOW: 4

## 6 Peak factors

1. LOST AT: "Lesson 0 sized the app from a day's traffic: 1 million people a day, 10 messages each ... Lesson 0 assumed the busy hour carries twice the average" (main line, mild): lesson 0's summary has none of these numbers, so I take them on trust; the numbers are restated, so nothing is lost. The real hesitation: "the German Wikipedia's busiest hour of the median day is 1.92 times that day's average ... the quietest hour of the average day is 0.21 of the average": "median day" and "average day" are two different constructions in one sentence pair; "median day" is defined only in the table's note and "average day" only in the figure's caption.
2. UNEXPLAINED: "median day" (until the table note); "average day" (until the figure caption); in the aside, "its busiest day's 1.40, its month's 1.39": how can the busiest day's factor exceed the month's? (each is over a different average, but that is not said); "steady state" in the Twitter quote; At scale box: "Ruby on Rails", "JVM", and how the architecture move relates to a peak.
3. EXPLAIN BACK: A peak factor is the busiest period's rate over the average, and it depends on the period. Wikipedia's September hours show about 2 for a one-region audience (German 1.92) and less for a global one (English 1.24), because one region sleeps at once; the month's busiest hour is higher again. The busiest second is sharper still (Twitter's 25 times), which no plan buys in servers: bursts go to headroom and queues, and known events are planned alone. The app's 115.7 messages a second at 1.92 gives 222 at the busy hour.
4. QUESTIONS:
   - "Short bursts are absorbed by the headroom of section 7 and by queues": 70% busy leaves 1.4 times room; how long a burst of what size can that absorb before the tail breaks, and how would I compute it?
   - "A product used in one region (most products, at first) should expect about 2": is Wikipedia page reading a fair stand-in for a chat product, whose use may cluster in evenings more sharply?
   - "the month's single busiest hour is higher again": the plan uses the median day; what happens on the month's busiest hour, is that what the spares or headroom are for?
5. MISCONCEPTION: That the hourly peak factor covers bursts, so a plan sized for 1.92 times the average is safe second by second.
6. FOLLOW: 4

## 7 Capacity planning

1. LOST AT: "Unlike the app copies, these have no headroom: 4.854 is what one GPU delivers with 16 requests always in flight (a closed-loop measurement), and random arrivals would queue in front of it. Sized at the same 70%, the tier would be 99 GPUs; the plan keeps 69 to show the arithmetic, and inference lesson 5 shows how to choose the operating point from an open-loop sweep with goodput." (main line). I have to guess which number is the plan's answer: the page has just taught that sizing without headroom is wrong, then keeps the wrong number, and every later figure (cost, $0.000231, 99.5%, 123 GPUs, the summary's 69) is built on it. "goodput", "operating point" and "vLLM" are unexplained.
2. UNEXPLAINED: "vLLM", "Qwen2.5-7B" (a model, guessable), "goodput", "operating point", "sweep"; "run cpu ... minus its idle use"; "a read takes 0.281 ms of the core" against section 3's 257 µs per read (two numbers for one thing, the difference unexplained); "floor and ceiling" in step 8 (defined only in the autoscaling aside); "PgBouncer", "shared pooler"; "m7i.xlarge", "vCPU", "on demand"; "LLM serving in production" at the end of the autoscaling aside (a dangling page title); "Kubernetes' Horizontal Pod Autoscaler", "network gateway", "provisioning service" (aside). In the "Which capacity is which" table: "The same, usable at a p99 under 50 ms: 217 reads/s", which is the evenly spaced figure section 2 said not to plan from; section 2's own answer was about 182.
3. EXPLAIN BACK: Capacity planning decides how much hardware, and when, so the busy hour meets the target even with a failure, at the least cost, from organic and inorganic demand and the lead time. The worked plan: 10 million messages a day at peak factor 1.92 is 222 messages and 889 reads a second; measured core costs (13.24 ms a message, 0.281 ms a read) give 3.19 cores, at 70% busy 5 copies, and with three zones 9 copies, whose 90 connections fit Postgres's 200. The model tier is 46 GPUs at 4.854 replies a second each, 69 with zones (99 if given the same 70% headroom), and it is 99.5% of the $96.36 an hour, $0.000231 a message. GPUs take months to arrive, so with 10% a month growth over 6 months one orders 123; app copies start in minutes.
4. QUESTIONS:
   - "the plan keeps 69 to show the arithmetic": then what is the plan's real answer, 99, and what is the real cost per message?
   - "Plan the copies to be at most 70% busy at the busy hour": section 2 found about 80% met a 50 ms p99 for this app; why 70 here, and does the target utilisation depend on the latency target?
   - "Sections 1 to 6 produced every input": the plan sizes app copies, connections and GPUs, but not Postgres's own throughput (889 reads a second) or Redis, and section 5 said to count the database's capacity without the cache. Is the database sized anywhere?
5. MISCONCEPTION: That the 69 GPUs carry the same headroom as the 9 app copies, so the fleet is safe at the busy hour; the page says they do not, but the summary repeats 69 without the caveat.
6. FOLLOW: 3

## Summary for later; What is still broken; growing diagram

1. LOST AT: None in the summary. "lesson 7, Queues, workers and delivery guarantees (Queues, streams and async work)": two titles for one lesson; which is it?
2. UNEXPLAINED: "job queue with workers" (lesson 0 named the block; fine); "the earlier version's laptop experiments" (Advanced tab; fine). The puzzle table's "One copy: 3,769 default reads a second" mixes with section 2's 4 ms-work numbers in the same cell: one is default reads, the other's 80% applies to the 4 ms reads.
3. EXPLAIN BACK: The summary restates the seven ideas with their numbers and answers the puzzle: the open generator's 1,469 ms is right because real users do not wait for each other. The term table and "You can now" list match the sections. Lesson 7 will move work that need not happen now onto a job queue.
4. QUESTIONS:
   - "Load balancing ... round robin left 40% of the slow copy's reads unanswered after 120 s": in a real product, what would the user have seen (a timeout error)?
   - "the database is now sized for the misses, so a cold cache is an outage risk": what is the standard defence beyond "warm it" (lesson 11?).
5. MISCONCEPTION: That "about 80% with random arrivals" is a universal usable share, rather than this app's figure at a 50 ms target.
6. FOLLOW: 5

## The three places most likely to make a newcomer give up

1. Section 3's flame graph paragraph: four new layer names (uvicorn, Starlette, FastAPI, middleware) and four function names with shares in one paragraph, with "stack" meaning a call stack and, a few lines later, a set of containers ("fresh stacks"), and "tracing" meaning two different things.
2. Section 7's model step and the "Which capacity is which" table: the plan teaches headroom and then keeps the GPU number without it (69 against 99), adds goodput and vLLM unexplained, and the table lists 217 reads/s as "usable" although section 2 concluded about 182; the reader ends unsure which numbers are the answer.
3. The opening setup and section 1's five-row table: run names, app v3, burn_ms, pinned cores and "stall reads left out of the statistics" before the idea is defined, then five rows that differ along two axes (loop type and "timed from") plus two k6 executors, with the "open but timed from its send" row resolved only two paragraphs later.

## The single change that would help most

In section 7, make the plan follow its own rule: size the GPU tier with headroom (99 GPUs, or state plainly that 69 is a floor and give the cost at 99), carry that through the cost, growth and summary, and replace 217 with about 182 in "Which capacity is which", so the numbers a reader takes away are the ones the lesson argued for.
