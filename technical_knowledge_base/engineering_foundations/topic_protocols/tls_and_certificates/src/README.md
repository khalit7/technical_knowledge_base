# Source of TLS: a secret agreed in public

## Rebuilt as lesson 6 (2026-12-16 course), 2026-12-26

Lesson 6 of the protocols course took the place of the older page "TLS and certificates". The plan is `lesson_plan.md`; the course's network is `../../src/world/`.

- **Runs**: `NAME=proto-<you>-1 sh lesson6/run.sh [names]` starts one container without a network and runs `lesson6/measure.py`: work, listen, change, fresh, second, shared, sizes, visible (all together under two minutes). The outputs are kept in `lesson6/out/`. `lesson6/on_the_way.py` stands on the middle router in the server's place and changes one word or one bit.
- **The listener's clock (corrected 2026-12-26)**: `listen` and `visible` record on the middle router's card "service". Before, they recorded on its card "line", where the 40 ms are added as a packet leaves, so the server's packets were seen 40 ms late and the times looked like those of somebody half way. The page gives all times on the laptop's clock: the recording starts 40 ms after the first packet left the laptop, so `fill.py` adds 40 (START).
- **After a new `listen`, `second` or `sizes` run read the text again**: the size of the certificate and its signature changes by a few bytes from run to run, and the text quotes totals. `check_numbers.py` finds what no longer fits.
- **Times** are the listener's in section 7's table and the laptop's in section 8. The table of section 8 is the median of five.
- **The browser box on the laptop** (`openssl s_client`) prints fewer lines with OpenSSL before 3.5; the page says so.
- **Build**: `bash build.sh` writes `../index.html`. `lesson6/fill.py` writes `parts/40_js_l6_data.js` and fills `@@OUT name@@` and `@@V name@@` from the runs. The reading time in `parts/10_header.html` is written by hand after `audit_pages`.
- **Figures**: `parts/51_js_l6_figs.js` (two animations, ten still figures, the live box); `parts/45_js_l6_toy.js` holds the toy agreement without any page.
- **Checks**: `lesson6/check_numbers.py` (text against runs and arithmetic), `node lesson6/check_lesson.mjs [folder]` (figures, animations, live box for all pairs of secrets, reduced motion), `terms.json` (term_order.py), `ledger.json` (ledger.py).
- **Advanced** is the older Reading tab (`parts/30_tab_adv_*.html`), ids and section numbers unchanged because other pages link to them. Corrected on the move: which messages go into the keys, RFC 9846 section numbers (it had RFC 8446's), `general_error`, the P-384 announcement, Certificate Transparency's rule, browser root stores, Node's system store, the Merkle tree draft, CIRG's second finding.
- **Handed to lesson 7 (certificates, `../certificates`) on 2026-12-26**: Advanced sections 4 to 7 and 9 with Figs. 4 to 6, their scripts (`29_js_cert.js`, `44_js_sc_chain.js`, `45_js_sc_mtls.js`, parts of `23_`, `25_js_read_b`, `27_`) and their data (chains, ACME, CT and CAA, rotation, trust stores). `parts/30_tab_adv_e.html` is what is left: one line for each section with its old id, linking to lesson 7. In `ledger.json` their 159 units are `owned:` by lesson 7; the 11 units on post-quantum signatures stay here (section 8). **`lab/` and `raw/` stay whole in this folder**: lesson 7's text names the scripts here, and `run_all.sh` and `recompute.py` still make and check all recordings.
- **Dated facts read on 26 December 2026**: Cloudflare's share, the statement of 5 December, nginx's default, RFC 9846, 8470, 10024.

What follows describes the older page, now the Advanced tab; where it says Reading, read Advanced. What it says about sections 4 to 7 and 9 and Figs. 4 to 6 is true of lesson 7 since the handover.

`sh build.sh` writes `../index.html` from `parts/` (same fail-safe shape as the root and siblings: each JS part in its own script, tab wiring last, error box).

## Parts (rebuilt 2026-10-24 to the teaching contract; split layout and 3D stages 2026-11-07)
| File | What |
|---|---|
| `01_head.html`, `05z_errbox.js.html` | Shell and page styles (flight rows, chips, dissector, inline figures `.tl-fig`, the template's eased-step rules) |
| `02_split.html` | The skill template, unchanged: the split layout, stage and step-list styles |
| `21_js_rd_common.js`, `99_js_tabs.js` | The explainer-page skill templates (`RD.anim` plays once in view; storage key `tls-page-tab`) |
| `25_js_s3.js` | The skill template, unchanged: renderer v2 (`window.S3`) and `S3.stage` |
| `10_header.html` | Title, subtitle with measured reading time, tab bar (Reading, Further reading) |
| `20_read_a.html` to `20_read_k.html`, `20_read_z.html` | Now `30_tab_adv_0.html` to `30_tab_adv_z.html` (f, g, i went to lesson 7; e is the list of what moved): the idea in one screen (core sentence, hero, recorded flight, you need, new terms, what to remember); 1 building blocks; 2 handshake (with the decrypted record stepper); 3 resumption and 0-RTT; 4 to 7 and 9 moved to lesson 7; 8 post-quantum; 10 ML serving; Reference (interview, dated changes, glossary, all closed) |
| `21_js_data.js` | Generated by `make_data.py` from `raw/` (do not edit) |
| `23_js_read_a.js` | Flight model and renderer (`window.TLS`), one-screen flight figure, DH toy, HRR table |
| `24_js_obs.js` | Before/after: observer view, TLS 1.2 against 1.3 |
| `25_js_read_b.js` | 0-RTT table, PQ survey text and speed bars |
| `26_js_pqflight.js` | Server first flight against the initial window, four key types |
| `27_js_figs.js` | Static figures (`window.TLF`): key schedule (the record to scale was removed 2026-11-19; revocation paths, termination hops and TLS inspection went to lesson 7) (the hero, the full/resumed/0-RTT comparison and the chain became stages) |
| `28_js_hs.js` | Handshake, decrypted stepper (was its own tab) |
| `40_js_sc_kit.js` | Shared scene pieces `TSK` (adapted from the SSH page's kit, plus certificate plates and ticks) |
| `41_js_sc_hero.js`, `42_js_sc_hs.js`, `43_js_sc_res.js` | The three 3D scenes: Fig. 1 hero, Fig. 2 handshake, Fig. 3 resumption and 0-RTT |
| `39_tab_more.html` | Further reading |

## Recordings (`raw/`) and how they were made (`lab/`)
Local on 127.0.0.1, ports 30200 to 30299, plus read-only handshakes (no HTTP request) to 12 public hosts, one fetch of Chrome's CT log list and CAA lookups over DoH to 1.1.1.1. Rerun everything: `WORK=<scratch> PYBIN=<python 3.13 with OpenSSL 3.5+> OPENSSL=<openssl 3.5+> NGINX_BIN=<nginx with OpenSSL 3.5+> sh run_all.sh` (the root Failure lab's OpenSSL 3.6.5 and nginx 1.31.6 builds were used; Docker for Pebble; private keys stay in WORK, only public certificates are copied to `raw/certs/`).

| Script | Output | What |
|---|---|---|
| `lab/pki.sh` | `raw/certs/` | Throwaway PKI: ECDSA root, intermediate, leaves, a SPIFFE client certificate; RSA, ML-DSA-44 and ML-DSA-65 chains |
| `lab/hs_record.py`, `lab/tlsparse.py` | `hs_tls13.json`, `hs_mtls.json`, `hs_tls12.json`, `hs_rsa.json`, `hs_mldsa44.json`, `hs_mldsa65.json` | The running request over TLS, every byte logged via MemoryBIO, decrypted with the key log; Finished and CertificateVerify recomputed. The JSON keeps the session secrets of each throwaway local connection (not private keys) so `recompute.py` can decrypt again |
| `lab/zero_rtt.py`, `lab/backend.py`, `lab/nginx_0rtt.conf.in` | `zero_rtt.json` | 0-RTT replay against two nginx front ends sharing a ticket key; RFC 8470 variant |
| `lab/hrr.py` | `hrr.json` | Key-share mismatches and HelloRetryRequest on a 50 ms emulated round trip |
| `lab/rotate.py` | `rotate.json` | Reloading a certificate into a live SSLContext |
| `lab/trust_matrix.py`, `lab/trust_client.py` | `trust_matrix.json` | Which trust-store variable each of 7 clients reads |
| `lab/hs_cost.py` | `hs_cost.json` | Full handshake, resumed, kept-alive (300 requests each) |
| `lab/public_chains.py` | `public_chains.json` | 12 public hosts: chain, fields, negotiated group |
| `lab/ct_caa.py` | `ct_caa.json` | CT log names for the SCTs seen; CAA records |
| `run_all.sh` (openssl speed) | `speed.txt` | Crypto operations per second, table lines only |
| `lab/acme_flow.py` | `acme_flow.json` | Hand-written ACME client against Pebble and pebble-challtestsrv in Docker |

`inputs/sources.md` is the fact check of every non-measured claim against primary sources (2026-10-05), with verdicts.

## Checks
- `python3 recompute.py` (needs `cryptography`; the system Python has it): re-decrypts five recordings and recomputes both Finished values, checks the decrypted response equals the root's recorded bytes, record overheads, hybrid share sizes, flights against the initial window, HRR cost, every surveyed leaf against the lifetime cap at its issue date and Chrome's SCT counts, and the small derived numbers. 0 failed (2026-10-24).
- `python3 check_embed.py`: the page embeds exactly a fresh `make_data.py` output of `raw/`, prose numbers match the recordings, no private patterns, local paths, private keys or tokens. 0 failed.
- `node src/check_ui.mjs <dir>` from the repo root: every control and every stage step at 390 px dark and 920 px light under reduced motion, fails on errors, NaN, undefined or null, sideways scroll; screenshots of every card and figure; then, with normal motion, the two animations play once scrolled into view and replay after a mode switch while the record widget does not, and under reduced motion none moves. 0 failures.
- `node src/check_stages.mjs [shots dir]` from the repo root (2026-11-07): the rollout rules at 1400 px light, 920 px light and 390 px dark: each stage and animation plays when scrolled into view, reaches its last step in every mode with one step-list item per step, stops redrawing off screen and never moves under reduced motion; the widget never plays by itself; splits are two columns only from 1100 px; and the recorded values written in the step lists equal the page's data. problems 0.
- `sh html_utils/checkpage.sh <this folder>`: fail=0, emdash 0, errbox 1, clipped 0.
- `python3 html_utils/ledger.py check <this folder>`: problems 0.

## 2026-11-07: split layout, five 3D stages, explained and autoplaying animations (the 2026-11-06 rollout)
- **Templates** `02_split.html`, `25_js_s3.js` (renderer v2), `21_js_rd_common.js` and `99_js_tabs.js` (key `tls-page-tab`) copied unchanged; `02_split.html` added to `build.sh` after `01_head.html`; the template's `rd-new` easing rules added to `01_head.html`.
- **Five 3D stages**, each with an `ol.sx` step list on the left and no per-step caption, all driven by `raw/` through `21_js_data.js`:
  - Fig. 1 `stg-hero` (5 steps) replaces the static sequence-diagram hero: the untrusted path, the two key shares (1,216 and 1,120 bytes) and the same secret at both ends, the chain (478 + 421 bytes) and its 70-byte signature checked against the trust store, Finished (52 bytes each way) over the transcript, then the AEAD pipe (277 + 17 = 294-byte request, token records 139 to 143 bytes). The hero legend became the step list. Data: `D.hs.tls13`.
  - Fig. 2 `stg-hs` (6 steps): the TLS 1.3 handshake as a ladder on the floor, every message a box whose height is its recorded size (yellow readable, blue encrypted), keys switching from handshake to application, the one round trip bracketed. The "Flight 1/2/3" prose became the step list. Data: `D.hs.tls13`.
  - Fig. 3 `stg-res` (modes "Resumed with a ticket", 4 steps, and "0-RTT and a replay", 6 steps) replaces the static full/resumed/0-RTT figure and the cost bars: two front ends sharing a ticket key and a backend counting billed generations; the 249-byte ticket, the medians and p90s of `hs_cost.json`, then the recorded replay (2,082-byte first flight, generations 2 to 5, RFC 8470's 425). Data: `D.cost`, `D.zr`. The run table moved into a closed block (provenance).
  - Fig. 4 `stg-chain` (7 steps) replaces the static chain figure and the five-item check list: the api.anthropic.com chain as sent (894, 675, 894 bytes) as stacked glass floors, the signatures walked up, path A (GTS Root R4 in the store) and path B (the GlobalSign cross-sign), the leaf's dates (recorded day marked), SAN and EKU. Data: `D.pub.hosts`. Which client holds which root is the section's example and the step list says so.
  - Fig. 6 `stg-mtls` (6 steps): CertificateRequest (53 bytes), the client's 921-byte certificate with its SPIFFE ID, CertificateVerify and Finished checked against the lab root, the client's bytes 1,913 against 2,958, the node agent issuing a short-lived SVID (structure; SPIRE's one-hour default linked), and rotation from `rotate.json` (0.74 ms reload; connection 1 keeps the old fingerprint). The rotation steps list moved into a closed block. Authorization on the SPIFFE name stays on Auth (its Fig. 4), linked.
- **2D animations with step lists**: the observer before/after (`sx-obs`, its captions moved into the list, regenerated on a mode switch), the ACME stepper (`sx-acme`, one item per recorded message; the card keeps the JSON as evidence) and the first flight against the initial window (`sx-fl`), regrouped from one step per segment into at most five explained stretches (first segment, rest of the window, the wait, the second window, the outcome). All three autoplay under the template's rules.
- **Widget**: the record-by-record decrypted list (19 to 22 records) is a widget (`auto:false`, the long-replay rule): it opens on record 1 and never plays by itself.
- **Splits**: the idea (Fig. 1; the recorded flight figure); 1 (record to scale, DH toy, key schedule); 2 (Fig. 2, the decrypted widget, the observer animation); 3 (Fig. 3); 4 (Fig. 4, the dissector); 5 (ACME, the lifetime chart); 6 (revocation paths); 7 (Fig. 6, termination hops); 8 (speed bars, the first-flight animation); 9 (TLS inspection). Full width: tool 4, HelloRetryRequest, ECH, the challenge table, CT, the eMudhra paragraph, clientAuth, the PQ urgency cards, MTC, the trust-store matrix (a table), section 10, Reference and Further reading.
- **Kept 2D**: certificate fields and the twelve-chain table, the 47-day schedule (a timeline), the revocation comparison, the post-quantum speed bars and the first flight in segments (sizes on one axis), the observer before/after (a sequence of labelled chips), HelloRetryRequest and the trust matrix (tables), the record to scale, the key schedule, termination and inspection diagrams (flat structure), the DH toy (a slider).
- **Removed**: the static hero, full/resumed/0-RTT and chain figures in `27_js_figs.js`, the cost bars in `23_js_read_a.js`.
- **Checks**: `check_ui.mjs` steps the stages too, and its never-autoplay assertion became "plays in view, never under reduced motion" (the widget never); `check_stages.mjs` is new (adapted from SSH).
- **Ledger**: 489 units (core 338, depth 145, fat 6): 6 re-keyed (80, 87, 164, 168, 173, 471: their sentences now sit in step lists), 7 added for the stages' content.
- **Length**: Reading core 42.1 to 45.3 min (9,681 to 10,428 words), closed 19.0 to 20.7, Further reading 1.8 unchanged. The growth is the step lists: the ACME list (34 recorded messages, text the old page showed one at a time and the audit did not count), the observer and first-flight lists, and the zero-RTT and resumption steps; the prose they replaced (the flight paragraphs, the check list, the hero legend, two captions) went. Nothing knowledge-bearing was cut; the run tables moved into closed blocks.

## The 2026-10-24 rebuild: what changed and why
- **Top**: the core sentence, a new static hero (the handshake as a sequence diagram: key shares, certificate and signature, Finished, AEAD records, one round trip, labels on the figure, a four-line legend tied to confidentiality, authentication and integrity), the recorded flight figure, "You need" and "Not here" links by id, new terms in a closed block. The three-property grid and "Forward secrecy is built in" became the hero legend; the symptom table is a closed block.
- **Both lab tabs moved into Reading**, beside the claims they prove: the Handshake, decrypted stepper into section 2 (it is the handshake), the Certificate dissector into section 4 (it is chain validation). Tabs left: Reading and Further reading.
- **Seven new static figures** for mechanisms that had none (all SVG at measured width, captions in HTML): the record to scale (section 1), the key schedule (1), full against resumed against 0-RTT (3), the real api.anthropic.com chain with its two paths to a root (4), revocation paths (6), termination hops (7), TLS inspection (9).
- **No autoplay**: `22_js_common.js` (played once on first view) was replaced by the skill template; mode switches no longer call `play()`; `check_ui.mjs` now tests both.
- **Depth closed**: ClientHello field list, what TLS 1.3 removed and RFC 9846's changes, the HRR measurement table, how the page decrypts, nginx and OpenSSL notes on 0-RTT, the X.509 field table and the twelve-chain survey table (both still drawn), ACME failure details, Let's Encrypt profiles, CAA/MPIC/DNSSEC, the revocation comparison table, SPIRE/Istio/Linkerd/IAM Roles Anywhere lifetimes, clientAuth dates per CA, the hybrid group table, deployment defaults, MTC plans and deadlines, the debugging toolkit, interview questions, dated changes and the glossary.
- **Deleted as fat** (6 ledger units): tab names and the Further reading cards of the removed tabs, a section pointer, a restated "ML-KEM is a KEM", a sub-heading.
- **Privacy**: the sentence about this laptop's DNS filter became a generic "a variant: a DNS filter".
- **No real images**: TLS has no physical object a photo would teach; diagrams carry every mechanism.

## Length judgement
| | Before (audit 2026-10-23) | After (2026-10-24) |
|---|---|---|
| Reading core (230 words a minute, `audit_pages.mjs`) | 50.7 min | 41.2 min |
| Reading, closed details | 4.1 min | 18.9 min |
| Other tabs, core | Handshake 2.5 + Dissector 1.9 + Further reading 2.1 | Further reading 1.8 |
| Visuals drawn in Reading (svg, canvas, img) | 1 | 9 |

Why 41 minutes is right: the page owns eleven concepts (handshake, key exchange and forward secrecy, certificates and chains, CAs and trust stores, validation failures, SNI and ECH, mTLS, resumption and 0-RTT, ACME, CT, debugging), each with a measured result from this page's own recordings. About 1,500 of the 9,500 core words are the text of the interactive cards (the decrypted record list, the dissector's fields and checks, the 0-RTT and trust tables), which the audit counts as reading. What was restatement or reference (field lists, per-CA dates, tables of statuses, interview answers, glossary) is closed. Further cuts would drop core units (every non-fat unit in the ledger is needed for one of the eleven concepts).

## Knowledge ledger (`ledger.json`)
481 units: core 330, depth 145, fat 6. 462 were drafted by `ledger.py init` from the old page (all tabs); 19 were added by hand for script-rendered tables and the new figures. Keys were chosen as the longest phrase of each unit that survives verbatim in the rebuilt page's static text (then checked by hand for the 19 that needed rewording); core or depth follows from whether the key sits outside or inside a closed block.

## Departures from the method
Part B fits. The "reproduces" check is decryption: the page's handshake numbers come from records that `recompute.py` decrypts again and whose MACs it recomputes.

## Findings worth passing on
- Python: `SSLContext.load_cert_chain()` called again on a live server context changes the certificate for new connections (the old page said a new context is required).
- requests ignores `SSL_CERT_FILE` (it reads `REQUESTS_CA_BUNDLE` or `CURL_CA_BUNDLE`), httpx 0.28 and Python's default context read it, and it replaces rather than extends the bundle.
- nginx 1.31.6 with OpenSSL 3.6.5 and shared stateless tickets accepted the same 0-RTT flight three times (two front ends); the RFC 8470 header plus a 425 from the backend stopped it.
- 10 of 12 ML-relevant public endpoints negotiate X25519MLKEM768; Bedrock (us-east-1) and github.com answered X25519.
- An ML-DSA-65 two-certificate server flight is 15,895 bytes, past TCP's 10-segment initial window; ML-DSA-44 (11,948) fits before CT timestamps.

## 2026-11-19: the record-to-scale figure removed (drawn on two pages)
- Section 1, Tool 1: the figure "The request grows by 17 bytes, and an observer still sees its size" (`#tl-aead`) duplicated Fig. 2 of the protocols root (`engineering_foundations/topic_protocols`, owner per OWNERS.md), which draws the same record (277 bytes of HTTP in a 299-byte record) inside every layer's wrapping. Replaced by a paragraph that keeps every number (277, 278 bytes of ciphertext, 1-byte content type, 16-byte tag, 294, 5-byte header, 299 on the wire, 17 bytes per token record) and links the root's Fig. 2. Tool 1 is full width now (no visual). Its code left `27_js_figs.js`; `check_ui.mjs` no longer looks for `tl-aead-card`. Ledger problems 0. Reading time about the same (a caption became a paragraph).
