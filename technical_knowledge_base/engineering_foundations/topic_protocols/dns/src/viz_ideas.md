# Visualisation ideas: DNS (2026-10-05)

Scored 1 to 5 on teaches-more-than-text (T), uses real data (D), cost (C, 5 = cheap). The question the page keeps returning to: where did the time (or the wrong answer) come from, cache, search list, lost packet or wrong server? The root already owns the six DNS cases of the Failure lab (linked by name) and the atlas entry; none is rebuilt here.

## Built

| Idea | T | D | C | Placement | Data |
|---|---|---|---|---|---|
| Pod resolver lab: two recorded getaddrinfo calls replayed packet by packet side by side (ndots:5 vs trailing dot, ndots:5 vs 1, glibc vs musl, lost packet, timeouts, dead server, SERVFAIL, TCP fallback), durations to one scale | 5 | 5 | 2 | own tab | tcpdump in each pod's namespace, `lab/exp_pod.py`; glibc 2.41, musl 1.2.6, CoreDNS 1.12.4, Unbound 1.25.2 |
| Resolution walk, before/after: cold with QNAME minimisation, cold without, warm; sequence diagram from the authoritative servers' own logs, counters (what the root learned) | 5 | 5 | 3 | Reading 2 | CoreDNS `log` plugin, `lab/exp_walk.py` |
| Message bytes: a real query, answer and CNAME answer parsed in the browser, every field clickable, compression pointers marked | 5 | 5 | 3 | Reading 3 | `lab/exp_wire.py` (dnspython client to Unbound) |
| DNSSEC chain stepper with four modes (valid, expired signatures, root key rolled with old anchor, NSEC proof); key tags recomputed in the browser; delv trace | 5 | 5 | 2 | Reading 9 | signed lab tree (`gen_zones.py`, ECDSA P-256), Unbound validating, delv |
| Real root keys: tags and DS digests recomputed from the root zone file, matched to IANA, plus the live key set over DoT | 4 | 5 | 4 | Reading 9 | InterNIC root.zone, IANA root-anchors.xml, `keytags.py` |
| Rebinding against an agent fetch tool, before/after (check-then-fetch-by-name vs resolve-once) | 5 | 5 | 3 | Reading 10 | attacker DNS server log and tool output, `lab/exp_sec.py` |
| Cache timeline: share of clients on the old address after a change, not lowered vs lowered first, 100 caches flipping, JVM and pinned-connection shares; plus negative-cache, failover and NS-move calculators | 5 | 3 | 3 | own tab | illustrative model (`32_js_cache_model.js`, renamed `30_js_cache_model.js` on 2026-11-07; checked against Python in `check_embed.py`); lab recording overlaid |
| Recorded TTL change and negative caching charts (resolver vs authoritative over 44 s) | 5 | 5 | 4 | Reading 5 | `lab/exp_cache.py` |
| Serve-stale ladder (default vs serve-expired) | 4 | 5 | 5 | Reading 5 | same |
| Tables from recordings: lost packet timings, dead server, error texts per libc, HTTP clients' query counts, ndots per name per libc, truncation, loop plugin | 4 | 5 | 5 | Reading 3, 6, 7 | `lab/out/pod.json` |
| Predict-then-reveal drills (9), interview questions (6) | 4 | 4 | 5 | Reading 13 | page numbers |

## Rejected or not possible

- A real `dig +trace` of a public name: every plain DNS packet from this laptop (and from containers on it) is answered by a local filter; recorded as the interception check and replaced by the private tree.
- A real Kubernetes cluster (kind): needs a privileged node container and more than the 1 GB cap; the pod's resolv.conf, glibc/musl and a real CoreDNS reproduce the DNS behaviour exactly, which is the part that matters. Kube-proxy DNAT and the conntrack races themselves were not reproduced; a relay that drops one packet shows their symptom.
- Timing the walk at internet distances with netem: it would only show delays chosen by hand; the root's measured cold and cached times are quoted instead.
- DoH and DoQ latency comparison from this laptop: TLS-inspected path for some destinations; the published IMC 2022 measurement is cited instead.
- A map of root server instances: a single dated count (2,045) teaches as much.
- Route 53 health-check simulator: a formula (interval x failures + TTL) in the Cache timeline tab is enough.

## What the methodology lacked

A rule for a lab that replaces an unreachable public system: say why the public path could not be observed, record the substitute with real software at real versions, and keep a few real public readings (here over DoT, certificate checked) so the lab is anchored to the world. Also: when a recording contradicts the old page (bare short names with ndots:1, "pooled" clients against a closing server), the recording wins and the correction is shown.

## 2026-10-24 rebuild
- Added: hero (static, process / resolver cache / authoritative servers with the failure causes), zone tree (lab and real, static), lost-packet bars (from the pod recordings, replaces the timing table), split horizon (static, illustrative, documentation addresses).
- Moved inline: Pod resolver lab (section 7), Cache timeline (section 5). Placements in the tables above that say "own tab" are now Reading.
- Rejected: a real image (nothing physical teaches DNS); a second walk animation for the hero (the walk stepper already exists, the hero is the static whiteboard picture).

## 2026-11-07: split layout and 3D stages (renderer v2)
- Built as 3D stages: Fig. 1 hero (one lookup as parties: stub, resolver with its cache as a stack of TTL slabs, the root, `test.` and `llm.test.` as a staircase down the tree; the warm lookup; the four failure causes), Fig. 2 the walk (replaces the 2D sequence diagram; one step per recorded exchange, what each server saw), Fig. 3 the cache under change (address change, negative caching, source stopped with serve-expired; recorded answers replayed in the long stretch), Fig. 4 the DNSSEC chain (zones as terraces, KSK, ZSK and DS as glass plates; replaces the 2D stepper; the rolled mode shortened to 3 steps: anchor, broken root, new anchor validates).
- Kept 2D: the zone tree (two trees side by side with zone-file detail read best flat), the byte explorer (a tool), the TTL and NXDOMAIN timelines and the lost-packet bars (time on an axis), split horizon (a small static diagram), the rebinding sequence (a 2D animation with step lists; four parties on a time axis read well flat), the resolver lab and the change planner (reader-driven widgets: long replays, case b).
- Not built: a slow authoritative server on the cache stage. The lab never recorded one; the stopped server (serve-expired answering after 1,809 ms) is the recorded case and is shown instead.

## 2026-11-19: Fig. 2 flat again
- Fig. 2, the resolution walk: from a 3D stage (`stg-walk`) to a 2D sequence (`sq-walk`, `28_js_seq.js`): five parties as columns (your process, the resolver, the root, `test.` and `llm.test.` servers), time down the card, one band per exchange. Its depth carried nothing (parties and hops, three-d.md "When 3D earns its place"); the question each server logged is now the arrow label, so the QNAME minimisation point reads straight down the root's column. Same three modes, step counts and recorded values from `DNSD.walk`; step list unchanged.

## 2026-12-26: lesson 4
- Built: the cast (static), one entry changes (before and after), the two packets (ladder), the walk (animation, ladder with five computers), Ana's minute (animation: truth against memory on one time line), the live box on the same drawing, three moves from the recording, asked too early, the order on your own computer.
- Kept as tables: kinds of entries, the three answers. Not built: a map of the world's resolvers (nothing to learn from it).
