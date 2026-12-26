# Visuals of lesson 6 (2026-12-26)

Used: the way with the listener on it, three things a stranger can do, XOR bit by bit, the key agreement with the listener's notes (animation), the live box for both secrets, 11 tens from three doublings, work against size (calculated, powers of ten), the stolen key on Friday, one bit with and without a tag, the handshake ladder with "own secret half + the other's public half = the key" for each side (animation), three visits in trips, the repeated 0-RTT records, locking with a public half (padlock and box), the size of the two hellos, the records of a streamed answer.

Not used: mixing paint as a picture of key agreement (it says "cannot be unmixed" without a reason, and the numbers do it exactly); the points of a curve (a drawing would need the rule for adding points, which nothing else here uses); a 3D handshake in the lesson (the older one stays in Advanced); a clock face for the remainder (one clause does it).

# Visualisation ideas: TLS and certificates (2026-10-05)

Ranks 4, 5, 7, 8 and 13, and the stages for the chain and for mTLS, are on the page of lesson 7 (`../certificates`) since 2026-12-26.

Scores: teaching value x data quality x novelty against the parent and siblings (1 to 5 each).

| Rank | Idea | Score | Data | Placement | Status |
|---|---|---|---|---|---|
| 1 | Handshake, decrypted: every record of the running request as observer and as endpoint, TLS 1.3, mTLS, TLS 1.2 | 5x5x5 | `raw/hs_*.json` (MemoryBIO capture plus key log, decrypted with HKDF and AES-GCM; Finished and CertificateVerify recomputed) | Tab | built |
| 2 | Before/after animation: what a passive observer sees, TLS 1.2 against 1.3, same request (counters: bytes, readable bytes, certificate visible, round trips) | 5x5x4 | same recordings | Reading s2 | built |
| 3 | Before/after animation: server first flight in TCP segments against the initial window, ECDSA, RSA, ML-DSA-44, ML-DSA-65 | 5x5x5 | `raw/hs_rsa.json`, `hs_mldsa44.json`, `hs_mldsa65.json` (real ML-DSA chains made with OpenSSL 3.6) | Reading s8 | built |
| 4 | Certificate dissector: 12 real public chains, fields with explanations, client checks with faults (date, name, missing intermediate, missing root) | 5x5x4 | `raw/public_chains.json` | Tab | built |
| 5 | ACME stepper: every JWS message of a real issuance against Pebble, plus DNS-01 wildcard, 6-day profile, failed validation, badNonce retry, ARI | 5x5x5 | `raw/acme_flow.json` | Reading s5 | built |
| 6 | 0-RTT replay table: one captured flight replayed to two nginx front ends, backend counts generations; RFC 8470 425 fix | 5x5x5 | `raw/zero_rtt.json` | Reading s3 | built |
| 7 | Lifetime schedule chart with surveyed leaves placed at their issue dates | 4x5x3 | BR 6.3.2, 4.2.1; survey | Reading s5 | built |
| 8 | Trust-store variable matrix (7 clients x 5 settings) | 5x5x4 | `raw/trust_matrix.json` | Reading s9 | built |
| 9 | One-screen flight figure (HTML rows, not SVG, so labels never clip) | 4x5x3 | `raw/hs_tls13.json` | Reading top | built |
| 10 | Diffie-Hellman toy with small primes and the attacker's brute-force count | 3x4x3 | computed | Reading s1 | built (labelled illustrative) |
| 11 | HelloRetryRequest table on a 50 ms emulated path | 4x5x3 | `raw/hrr.json` | Reading s2 | built |
| 12 | Crypto speed bars (openssl speed) and handshake cost bars (full, resumed, kept-alive) | 3x5x3 | `raw/speed.txt`, `raw/hs_cost.json` | Reading s3, s8 | built |
| 13 | Rotation result (same SSLContext reloaded; old connection keeps old identity) | 4x5x4 | `raw/rotate.json` | Reading s7 | built |

## Rejected
- Re-timing TLS 1.2 against 1.3 and cold against resumed on an emulated path: the parent's On the wire tab owns it; linked.
- Re-running the eight TLS failures with five clients' error text: the parent's Failure lab owns them; linked by case name.
- Key-schedule tree animation (early, handshake, master secrets): the key log only exposes traffic secrets, so the upper half of the tree could not be shown with real values; the decrypted-records tab teaches the useful part.
- crt.sh search box: needs network from the page (sandboxed iframe); CT logs are named from the real SCTs instead.
- Merkle Tree Certificate size bar: no implementation to measure; stated in prose from the draft, not drawn.
- OpenSSL s_server anti-replay demo: the single test gave "Early data was rejected" even for the legitimate client, so it did not isolate the replay; dropped rather than shown ambiguously.

## What the methodology lacked
Protocol pages have no published figures to reproduce; the equivalent check here is decryption: the page's numbers come from records that `recompute.py` re-decrypts, and whose Finished MACs it recomputes from the key log.

## 2026-10-24 rebuild (teaching contract)
- Moved inline: rank 1 (Handshake, decrypted) to Reading section 2 and rank 4 (Certificate dissector) to section 4; both explain one mechanism, and the prose described them in words one click away.
- Added, static SVG at measured width (kind of concept: structure or process shown as stills): hero sequence diagram (key shares, certificate and signature, Finished, AEAD records); a record to scale (277 + 1 + 16 behind a 5-byte header); the key schedule, simplified (inputs, HKDF, six outputs; the earlier rejection was of an animated tree with real values, which the key log cannot supply; this one is structural and says it is simplified); full against resumed against 0-RTT handshakes with the replay; the real api.anthropic.com chain with the cross-sign and two paths to a root; revocation paths; termination hops on a serving path; TLS inspection and which clients trust it.
- Rejected: an MTC size bar (still no implementation to measure); photos (nothing physical to show).

## 2026-11-07 rollout (split layout, renderer v2)
- Built as 3D stages: the hero (four tools assembling one connection), the handshake ladder (message heights are recorded sizes), resumption and 0-RTT on a fleet (two front ends, a shared ticket key, a generation counter), chain validation (certificates as stacked glass floors, two paths to a root), mTLS with issuance and rotation. Each replaces a static figure or a caption carousel; data from `raw/` via `21_js_data.js`.
- Kept 2D, by kind: certificate fields and the survey table, the 47-day timeline, revocation comparison, post-quantum speed bars and the first flight in segments (one axis), the observer before/after (chips in sequence), tables (HRR, trust matrix), flat structure diagrams (record, key schedule, termination, inspection), the DH slider.
- Rejected: a 3D trust-store matrix (a table reads better); a 3D lifetime staircase (a timeline is flat); one stage step per decrypted record (19 to 22 frames: kept as a reader-driven widget instead).

- 2026-11-19 Record to scale (section 1, `#tl-aead`): removed, drawn on two pages; the protocols root owns it (Fig. 2). Its numbers moved into the Tool 1 paragraph with a link to the owner.
