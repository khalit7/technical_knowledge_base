# Visual ideas for the MCP page

## Lesson 17 (Reading tab, 2026-12-26)

| Idea | Placement | Status |
|---|---|---|
| Twelve lines against seven plugs | opening | built |
| Who reads and writes, who acts | section 1 | built |
| One question all the way round, six steps | section 2 | built (animation: the change of place is the point) |
| Two questions, the second answered first | section 3 | built |
| What of a list entry reaches the model | section 4 | built |
| Three failures, three readers | section 5 | built |
| Be the client: 14 recorded lines | after section 5 | built (live box) |
| The glued line, three steps | section 6 | built (animation) |
| From the function to the list entry | section 7 | built |
| Who says "now" | section 8 | built |
| Bytes of each line, both generations | section 9 | built |
| A 3D stage of the round trip | section 2 | not built: depth says nothing here |

## The older page, now Advanced

Central question: what actually crosses the wire between host, client and server, and what breaks when you deploy it?

| # | Idea | Placement | Score (computable 2, reproduces/measures 2, shows what prose cannot 2, absent elsewhere 2, animation 1, minus cost) | Status |
|---|---|---|---|---|
| M1 | Two replicas: one confirm-then-delete call through a round-robin balancer, 2025-11-25 session against 2026-07-28 MRTR, with affinity and shared-key toggles; lanes, replica memory, counters, every recorded message | Own tab | 2+2+2+2+1 = 9 | built |
| M2 | Compatibility matrix 3 x 3, predict then click to reveal, with the wire of each cell | Reading s6 | 2+2+2+2 = 8 | built |
| M3 | OAuth flow stepper: 15 recorded exchanges with stage strip and captions | Wire lab | 2+2+1+2+1 = 8 | built |
| M4 | Transport table (cold, warm, bytes) and each transport's opening messages | Reading s4, Wire lab | 2+2+1+2 = 7 | built |
| M5 | Hostile-request table (header mismatch, versions, Origin, Host, tampered requestState) | Reading s4, Wire lab | 2+2+1+2 = 7 | built |
| M6 | Predict-then-reveal drills (unknown tool, JSON or SSE, round robin with per-process keys) | Reading | 2+1+2+2 = 7 | built |
| M7 | Stateless-vs-session animation of a single call | none | already on the root page (section 9); M1 extends it to replicas | rejected (duplicate) |
| M8 | Scripted-agent attack lab (injection, poisoned tools) with host policy toggles | none | dropped during the build; threats taught from primary sources, root's benign recording linked | rejected |
| M9 | Registry growth chart | none | counts not confirmable from a primary source today | rejected |
| M10 | Latency bar chart across transports | none | all within 1 to 3 ms on loopback, noise up to 0.5 ms; a table says it better | rejected |

What the methodology lacked: guidance for protocol pages, where the measurable object is a message sequence, not a curve; the replacement was "record it, replay it, count it".

## Rebuild of 2026-10-24 (teaching contract)
| # | Idea | Placement | Status |
|---|---|---|---|
| M11 | Hero: roles (model API, host and clients, local and remote servers, authorization server) with the loop numbered 1 to 4 | Reading top | built (the audit found no roles diagram) |
| M12 | Envelope before/after: the same tools/call under both eras, bytes to scale, `_meta` highlighted | Reading s2 | built |
| M13 | Anatomy of a tool definition and result | Reading s3 | built |
| M14 | The two transports side by side | Reading s4 | built |
| M1 | Two replicas stepper | moved from its tab to Reading s5 | moved; no longer plays on a mode switch |
| M3 | OAuth flow | moved from the Wire lab to Reading s7, now a drawn sequence diagram | moved and drawn (the audit found no flow diagram) |
| M15 | Token passthrough before/after | Reading s7 | built |
| M16 | Trust map: five attacker positions with their controls | Reading s8 | built; an attack walkthrough was rejected (rejected pattern: step-by-step attack routes) |
| M17 | Confused deputy sequence | none | rejected: an attack route; explained in text with the specified mitigation |
| M18 | Real image (MCP Inspector screenshot) | none | rejected: a UI screenshot teaches nothing a diagram does not, licence unclear |

## Rollout of 2026-11-07 (split layout, renderer v2)
| # | Idea | Placement | Status |
|---|---|---|---|
| M19 | Hero as a 3D stage: host platform with policy and clients, two servers, model API, authorization server; one tool call stepped | Reading top | built (replaces M11) |
| M20 | Session lifecycle: client and server as glass plates, each recorded stdio message a row to scale, legacy against 2026-07-28 | Reading s2 | built (new) |
| M21 | The two transports in depth: pipes to a child process against POST through a gateway, the event stream, hostile requests, warm medians as columns | Reading s4 | built (replaces M14) |
| M22 | Two replicas as a stage, four modes from the recording | Reading s5 | built (replaces M1's 2D stepper) |
| M23 | The OAuth discovery flow as a stage, seven stretches over the 15 recorded exchanges | Reading s7 | built (replaces M3's 2D sequence) |
| M24 | Token passthrough in 3D | none | rejected: Auth's Fig. 5 owns the 3D passthrough and exchange; this page keeps its flat before/after and links Auth |
| M25 | Trust map in 3D | none | rejected: five positions with numbered controls read best flat; the threat list stays a table (brief) |
| M26 | Envelope, version table, compatibility matrix in 3D | none | rejected: bytes as text and tables read best flat (brief) |

2026-11-19: Fig. 1, the hero, from a 3D stage (`stg-hero`) to a 2D sequence (`sq-hero`, `28_js_seq.js`): seven parties as columns (model API, host, client 1, client 2, local server, ckpt-tools, authorization server), time down the card, the same six steps. Its depth carried nothing (parties and one tool call, three-d.md "When 3D earns its place"). Every label kept (the 1,818-byte tools/list answer from the recording); step 1's "at the back" dropped from the list since there is no back now.
