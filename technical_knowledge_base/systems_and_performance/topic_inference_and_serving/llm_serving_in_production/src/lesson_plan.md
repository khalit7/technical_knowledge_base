# Lesson 12 plan: Serving in production: a fleet of replicas

Course plan row 12 (`../../src/course.md`). Question: how does one engine become a service that thousands rely on? Slogan: "A fleet is many engines and a router that knows their caches."

Prerequisites: lessons 4 (blocks, prefix caching), 5 (first-token time, p99, the knee, open-loop arrivals), 6 (step costs). Next: Serving: choosing and sizing, read last.

Honest scale: two consumer cards in one machine, a fleet of two. Larger numbers are published ones, dated, in "At scale" boxes, or the Advanced tab's simulations.

| # | Core idea | Instance first | Measured by |
|---|---|---|---|
| 1 | A fleet behind a router | one engine against two, then one replica dies | `stop` (kill) |
| 2 | Cache-aware routing | six requests, 6,900 against 3,300 tokens read by hand | `route` (own) |
| 3 | Cache against load | new users behind one system prompt; the switch at n = 10 | `route` (shared) |
| 4 | Cold start | one start, phase by phase | `cold` |
| 5 | Autoscaling | the utilisation counter at a tenth of the load | `util`, `ramp` |
| 6 | Draining | a replica asked to stop in the middle of answers | `stop` (term, drain) |
| 7 | Multi-LoRA | 100 customers: 1,520 GB or 2 GB | `lora` |
| 8 | Signals and the bill | what a user says, then what to watch; one division | arithmetic |

Linked, not re-taught: load balancing and scaling in general (SWE 6), rollouts (SWE 13), burn rates (SWE 12), LoRA training (PEFT), prices (Hardware: choosing and sizing), radix cache (lesson 7).
Advanced: the October 2026 page whole, as A1 to A9. Terms: `terms.json`.
