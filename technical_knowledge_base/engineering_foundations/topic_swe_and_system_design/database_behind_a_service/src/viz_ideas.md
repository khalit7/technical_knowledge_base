# Visual ideas, lesson 2

Built: the app's blocks with this lesson's wall (world `systemDiagram`); the schema (five tables, keys, foreign-key arrows); index bars on a log scale (inside Postgres and at the client); a failed handler with and without a transaction; the lost-update stepper (two requests, one credit, three fixes, autoplaying with a step list); the pool under load (world `latencyLoad`, log y); holding a connection through the model call (one dot per message over time); migration timelines (slowest read and write per 100 ms, one button per change).

Not built, possible later:
- The B-tree itself, three levels with page fan-out, as a static diagram (the Storage engines page owns the reference visual; link instead).
- A live lock-queue animation: the long transaction, the waiting ALTER and the requests piling up behind it, step by step (the measured timeline carries it now).
- An interactive pool sizer (rate, hold time, copies, against max_connections): the check exercise does it by hand.
