# The running world of the protocols course

**Everything is ready since 2026-12-26: image `proto-world:2` (current; `proto-world:1` is older and has no resolver), `netw.py`, 23 stages, 22 failures, by-hand numbers, drawings.** What does not run is listed near the end.

## The story
Ana types "What colour is the sky?" on her laptop. The chat service chat.test answers "The sky is blue." in five word pieces: `The`, ` sky`, ` is`, ` blue`, `.`. Between the two lie a home router, a router in the middle and a front proxy. One way takes 40 ms, a trip (there and back) 80 ms. The model stand-in needs 200 ms for the first piece and 50 ms for each further one. Every lesson adds one computer, one agreement or one fault.

The computers are network namespaces inside one sealed container: each has its own addresses, routes, firewall and open ports, and shares the kernel and the clock with the others. The programs are real (nginx, Unbound, curl, OpenSSL, OpenSSH); the model, the login server, the calendar and the painter are small Python files written for the story.

## Map: names and addresses
| Computer | Address | What it is | First lesson |
|---|---|---|---|
| laptop | 192.168.1.20 | Ana's computer | 0 |
| router | 192.168.1.1 at home, 198.51.100.7 outside | home router with address translation; everybody outside sees 198.51.100.7 | 1 |
| middle | 198.51.100.1, 192.0.2.1, 203.0.113.1 | one router on the internet; the switches (loss, silence, refusal) sit here | 1 |
| resolver | 192.0.2.53 | the name server the laptop asks (Unbound), with the cache | 4 |
| root, test and chat.test servers | 192.0.2.10, .20, .30 | the three sources the resolver asks; 10 ms one way from it | 4 |
| front | 203.0.113.10 (chat.test), .77 (its new place), 10.0.0.10 inside | front proxy (nginx) | 0, taught in 10 |
| app | 10.0.0.11 | the chat service | 8 |
| model, model2, model3 | 10.0.0.12, .13, .14 | model stand-ins | 8, 12 |
| login.test | 203.0.113.20 | login server | 16 |
| tools.test | 203.0.113.30 | tool server (MCP), one tool: `look_at_sky(city)` | 17 (local), 18 |
| calendar.test | 203.0.113.31 | Ana's calendar, belongs to somebody else | 16 |
| painter.test | 203.0.113.32 | somebody else's agent (A2A), scripted | 19 |
| jump.test | 203.0.113.40, 10.0.0.40 inside | jump host | 20 |
| cluster | 10.0.0.50 | machine that the laptop cannot reach directly | 20, 21 |
| customer.test | 203.0.113.60 | a customer's server that receives webhooks | 14 |

People: Ana (`ana`), and Ben, a user the jump host does not know. The address ranges are reserved for documentation, `.test` for tests. Names that are wrong on purpose: `chatt.test` (does not exist), `shop.test` (on the wrong certificate).

## Words
One meaning per word. "Mentions" means: named once, not used as the course's word.

| Word | Meaning in this course | Defined in | Mentions, and what to avoid |
|---|---|---|---|
| trip | there and back, 80 ms; short for round trip | 0 | RTT, round trip time |
| one way | one direction, 40 ms | 0 | latency; never "trip" for one direction |
| client, server | who asks, who answers, in one conversation; the front proxy is both | 0 | |
| packet | what IP carries: addresses and up to 1,460 bytes of TCP or UDP | 1 | datagram |
| address | an IP address | 1 | |
| router | passes packets on, knows only the next step | 1 | gateway |
| address translation | the home router puts its own address on what leaves | 1 | NAT |
| Ethernet frame | the envelope for one cable; always with "Ethernet" | 1 | |
| port | a number that says which program on a computer is meant | 2 | |
| connection | what both ends remember about one TCP exchange | 2 | |
| segment | not used: say "packet" | mentioned in 2 | |
| socket | the program's end of a connection, only in code | mentioned in 2 | not a synonym for port |
| window | how many bytes may be on the way unconfirmed; "receive window" or "congestion window" where it matters | 3 | context window belongs to the model |
| resolver | the name server that asks for you and remembers | 4 | recursive resolver |
| time to live | how long an answer may be kept; packets have a "hop limit" instead | 4 | TTL for both |
| handshake | the messages that agree on something before the question | 2, 6 | |
| record | what TLS encrypts as one piece | 6 | DNS entries are "DNS entries", first mention "(called records)" |
| certificate, authority | a signed statement that a key belongs to a name; who signs it | 7 | name servers are "sources", not authorities |
| request, answer | the two HTTP messages | 8 | response |
| header, body | a named line before the content; the content | 8 | the fixed bytes of TCP and IP are "TCP's 32 bytes", not headers |
| HTTP/2 stream | one request with its answer inside a shared connection | 9 | never "stream" alone |
| HTTP/2 frame, WebSocket frame | the pieces of these two protocols, always with the name | 9, 14 | |
| proxy | stands in between and holds two connections | 10 | load balancer, gateway |
| timeout, deadline | how long one side waits; a time limit that travels with the request | 10, 12 | |
| idempotency key | a name for one intention, so that sending it twice has one effect | 11 | not a secret |
| streamed answer, event | an answer that has not ended yet; one piece of it | 13 | |
| word piece | the model's token | 0 | "token" for it only once |
| API key, encryption key, SSH key, host key | always in full | 15, 6, 20 | "key" alone only right after the full name |
| login session, SSH session | always in full | 15, 20 | MCP sessions are gone since 2026-07-28 |
| access token | a signed note that lets an app do something for a short time | 15, 16 | never "token" alone |
| code | OAuth: "one-time code"; HTTP: "status" | 16, 8 | |
| tool, task | a call has an answer; a task has a state | 17, 19 | |
| channel | one of several conversations inside one SSH connection | 21 | |

## Lesson by lesson
| Lesson | Command (`sh run.sh stages/..`) | What it shows, one run each unless it says median |
|---|---|---|
| 0 | s00_whole_trip.py | name ready at 81 ms, connection 161, key 242, first piece 527, last 727 (the run with the median first piece of 5); again on the open connection first piece 282; 4 trips and 1 |
| 1 | s01_ping_traceroute.py | ping 80 ms; three steps; hops left 64, 63, 62; the sender's address changed by the home router |
| 2 | s02_tcp.py, s02_tcp_lost.py | answer after 564 ms (the word pieces included); with the question lost once 848 ms, sent again after about 285 ms |
| 3 | s03_window.py | 100,000 bytes: 70 packets in groups of 10, 20, 40; 5 MB at 50 Mbit/s: 6.37 s with a 64 KiB window, 1.25 s with Linux's own |
| 4 | s04_dns.py (70 s) | look-up 140 ms when nobody has it (80 + 3 x 20), 80 ms from the cache; the name moves; "does not exist" is remembered too |
| 5 | failures f03 to f07 | refused, silent, reset, forgotten, too big |
| 6 | s06_tls_listener.py | a listener reads the question without TLS; with TLS only the name chat.test. TLS 1.3, X25519MLKEM768 |
| 7 | s07_certificates.py, f08 to f11 | the chain: chat.test, World Issuing CA, World Root CA |
| 8 | s08_http_by_hand.py | the 137 bytes typed by hand; 404, 400, 304; the second of two changes gets 412 (ETag, If-Match) |
| 9 | s09_twenty_questions.py | HTTP/1.1: 183, 366, 547, 728 ms; HTTP/2 and HTTP/3: all by 188 ms; one packet lost: 20 of 20 late, 1 of 20 late |
| 10 | s10_proxy_hangs_up.py (90 s), f12, f13 | 504 after 60.4 s; streaming keeps the same proxy quiet; curl's own limit; a retry |
| 11 | s11_sent_twice.py, f16 | paid 40 instead of 20; with a key 20; 422 for a reused key; 429 with Retry-After |
| 12 | s12_grpc.py | 25 bytes on the wire; deadline of 250 ms: caller gives up at 252 ms and the model stops; one copy does 12 of 12, then 4, 4, 4 |
| 13 | s13_events.py, f14, f15 | the events with their bytes and times; cut after two, resumed with Last-Event-ID |
| 14 | s14_websocket_stop.py, s14_webhook.py | stopped after 7 of 40 pieces; signature good, seen before, and three refused |
| 15 | s15_key_cookie_token.py | who has to look something up; what still works after logging out |
| 16 | s16_oauth_pkce.py, f18, f19 | every message from Connect to reading; writing refused; the one-time code used twice |
| 17 | s17_mcp_local.py | every message over standard input and output; no model is called |
| 18 | s18_mcp_remote.py, f17 | 401, where to log in, token, three calls: 36 packets, 6 trips |
| 19 | s19_a2a.py | submitted, input required, working, completed; one task rejected |
| 20 | s20_ssh_jump.py, f20, f21 | a login and one command: 936 ms to the output, 12 trips with the closing; through the jump host |
| 21 | s21_ssh_tunnel.py, f22 | tunnel to a page on the cluster machine; new login 1,024 ms, one more channel 165 ms (medians of 5); a copy goes on after a cut; tmux |
| 22 | all failures | one broken trip after another |

## By hand
`python3 by_hand.py` prints all of them; `check_world.py` works them out a second way and compares counts with captures.

- **Lesson 0.** Name 80 + connection 80 + key 80 + question 80 = 320 ms, 4 trips; model 200: first piece 520 ms, then 570, 620, 670, 720. On the open connection: 80 + 200 = 280 ms, then 330, 380, 430, 480. Saved: 240 ms. (The resolver already has the name here.)
- **Lesson 1.** Hops left: 64 at the sender, 63 after the first router, 62 after the second.
- **Lesson 3.** 100,000 bytes / 1,448 per packet = 70 packets, 88 bytes in the last. 10 + 20 + 40 = 70: 3 trips, 240 ms after the connection stands. Room in three trips: 101,360 bytes, 1,360 to spare. 5,000,000 bytes with 65,536 per trip: 819,200 bytes/s, 13.1% of 50 Mbit/s (6,250,000 bytes/s), 77 trips, 6.1 s against 0.8 s. Window that fills the line: 500,000 bytes.
- **Lesson 4.** Time to live 60 s. Asked at 0 s (60 left) and 20 s (40 left); the name moves at 25 s; at 45 s still the old address (15 left); at 65 s the new one. Old address for 35 s after the move.
- **Lesson 6.** Public: 19 and 10. The laptop keeps 3 and sends 12 (10, 5, 12). The server keeps 4 and sends 6 (10, 5, 12, 6). Both get 7: laptop from 6 (6, 17, 7), server from 12 (12, 11, 18, 7). A listener tries 10, 5, 12 and has it: real numbers are too large for that.
- **Lesson 8.** Lines 28 + 17 + 32 + 20 + 2 = 99 bytes, body 38 (the question alone 23), together 137. TLS +22 = 159, TCP +32 = 191, IP +20 = 211, Ethernet +14 = 225 (229 with its 4-byte checksum).
- **Lesson 9.** The model needs 100 ms for a whole answer here. Six connections, four rounds of 180 ms = 720 ms; one connection with twenty HTTP/2 streams: 180 ms.
- **Lesson 12.** The question in protobuf: 2 + 23 = 25 bytes (30 with gRPC's 5), JSON 38.

Do not set the two 240 ms (saved in lesson 0, the file in lesson 3) side by side: they are different things. Measured values lie a little above the paper ones: a few ms of work, and in lesson 3 81 trips instead of 77 because the window starts small.

## Failures
One command each: `sh run.sh failures/f03_refused.py`. All: `python3 failures/run_all.py`. Full text in `out/`, the main lines here and in `numbers.json`.

| Script | Lesson | What | Text |
|---|---|---|---|
| f01_name_not_found | 4 | name not found | `curl: (6) Could not resolve host: chatt.test` / `httpx.ConnectError: [Errno -2] Name or service not known` |
| f02_old_address | 4 | the old address from a cache | `curl: (7) Failed to connect to chat.test port 443 after 181 ms: Could not connect to server` |
| f03_refused | 5 | connection refused | `curl: (7) Failed to connect to chat.test port 8443 after 181 ms: Could not connect to server` / `httpx.ConnectError: [Errno 111] Connection refused` |
| f04_silence | 5 | timeout by silence | `curl: (28) Connection timed out after 13002 milliseconds` / `httpx.ConnectTimeout: timed out` |
| f05_reset | 5 | connection reset | `curl: (56) Recv failure: Connection reset by peer` / `httpx.ReadError: [Errno 104] Connection reset by peer` |
| f06_forgotten | 5 | an idle connection forgotten by the router | `8 s later:       TimeoutError: timed out, after 6.0 s` |
| f07_too_big | 5 | a packet too big | `From 192.168.1.1 icmp_seq=1 Frag needed and DF set (mtu = 1300)` / `curl: (28) Operation timed out after 6002 milliseconds with 0 bytes received` |
| f08_expired | 7 | the certificate has expired | `curl: (60) SSL certificate problem: certificate has expired` / `httpx.ConnectError: [SSL: CERTIFICATE_VERIFY_FAILED] certificate verify failed: certificate has expired (_ssl.c:1029)` |
| f09_wrong_name | 7 | the certificate is for another name | `curl: (60) SSL: no alternative certificate subject name matches target hostname 'chat.test'` / `httpx.ConnectError: [SSL: CERTIFICATE_VERIFY_FAILED] certificate verify failed: Hostname mismatch, certificate is not valid for 'chat.test'. (_ssl.c:1` |
| f10_missing_intermediate | 7 | the server does not send the certificate in the middle | `curl: (60) SSL certificate problem: unable to get local issuer certificate` / `httpx.ConnectError: [SSL: CERTIFICATE_VERIFY_FAILED] certificate verify failed: unable to get local issuer certificate (_ssl.c:1029)` |
| f11_unknown_authority | 7 | signed by an authority that the laptop does not know | `curl: (60) SSL certificate problem: unable to get local issuer certificate` / `httpx.ConnectError: [SSL: CERTIFICATE_VERIFY_FAILED] certificate verify failed: unable to get local issuer certificate (_ssl.c:1029)` |
| f12_502 | 10 | 502 Bad Gateway | `<head><title>502 Bad Gateway</title></head>` |
| f13_504 | 10 | 504 Gateway Time-out | `<head><title>504 Gateway Time-out</title></head>` |
| f14_buffering | 13 | a proxy that buffers the stream | `proxy_buffering off [(603, 'The'), (653, ' sky'), (703, ' is'), (753, ' blue'), (803, '.')]` / `proxy_buffering on  [(742, 'The'), (742, ' sky'), (742, ' is'), (742, ' blue'), (742, '.')]` |
| f15_cut_after_200 | 13 | a stream cut after status 200 | `data: {"message": "error: the model broke off"}` / `curl: (18) transfer closed with outstanding read data remaining` / `curl: (92) HTTP/2 stream 1 was not closed cleanly: INTERNAL_ERROR (err 2)` |
| f16_paid_twice | 11 | repeated without a key | `try 1 ReadTimeout The read operation timed out` / `try 2 {'bought': 20, 'credits': 40}` |
| f17_wrong_audience | 18 | a token for another server | `HTTP/1.1 401 Unauthorized` / `{"error": "invalid_token", "error_description": "Authentication required"}` / `{"error": "InvalidAudienceError: Audience doesn't match"}` |
| f18_expired_token | 16 | an expired access token | `HTTP/1.1 401 Unauthorized` / `{"error": "ExpiredSignatureError: Signature has expired"}` |
| f19_wrong_signature | 16 | a wrong signature | `HTTP/1.1 401 Unauthorized` / `{"error": "InvalidSignatureError: Signature verification failed"}` / `{"error": "InvalidAlgorithmError: The specified alg value is not allowed"}` |
| f20_host_key_changed | 20 | host key changed | `@    WARNING: REMOTE HOST IDENTIFICATION HAS CHANGED!     @` / `Host key verification failed.` |
| f21_permission_denied | 20 | permission denied | `ana@jump.test: Permission denied (publickey).` / `ben@jump.test: Permission denied (publickey).` |
| f22_tunnel_closed_port | 21 | a tunnel to a closed port | `curl: (56) Recv failure: Connection reset by peer` / `the ssh command says: channel 2: open failed: connect failed: Connection refused` |

To say plainly on the pages:
- curl 8.14 never says "refused": it says "Could not connect to server" (after one trip), Python says "Connection refused". Silence is code 28.
- The repeated SYN: 0, 1, 2, 3, 4, 5, 7, 11 s (Linux 6.8).
- A missing intermediate and an unknown authority give the same text in curl and Python; `openssl s_client` shows the difference (how many certificates arrive, and who signed them).
- In f07 the small answer arrives and the 100,000 bytes hang: that is how to recognise it.
- In f15 the status was 200 before the cut: only the missing last event, or curl's (18) and (92), says that something is missing.
- The full reason for a refused access token is in the tool server's log; the caller only gets `invalid_token`.

## How to run
- `docker build -t proto-world:2 .` (the only step that uses the internet).
- `NAME=proto-<you>-1 sh run.sh stages/s02_tcp.py`. `KEEP=1` writes `out/`. Your own script: `MORE="-v /your/folder:/mine:ro" sh run.sh /mine/x.py`. At most two containers at once.
- All stages: `sh stages/run_all.sh` (under 3 minutes). Then `python3 build_numbers.py`.

```python
from netw import *
with World('front', 'app') as w:                     # laptop, routers and name servers are always there
    w.drop_nth(1, 'up', port=80)                     # exactly the first packet of 100 bytes or more towards the service
    cap = w.capture('laptop', filt='tcp port 80')
    w.show('laptop', 'curl -s http://chat.test/health')
    rows = cap.stop(); print_rows(rows); print(count(rows))
```
Switches: `delay(ms, rate, loss, seed)`, `drop_nth`, `silent`, `refuse`, `cut`, `mend`, `forget` and `nat_idle` (home router), `small_line`, `dns(name, address, ttl)`, `model(first_ms, gap_ms, stop_after, fail)`, `app_state(limit, slow_ms)`, `start_front(cert=, read_timeout=, buffering=, http2=)`.

What a script must respect:
- `trips(rows)` counts trips one after the other as one computer sees them. Look at the rows before you quote it.
- The resolver keeps names between commands of one World: `w.resolver('flush_zone .')` forgets them.
- Hardware addresses are known from the start, so no ARP question appears; segmentation offload is off, so a captured packet is a real packet.
- `w.show(...)` shortens signed tokens; `print(w.run(...))` does not.
- Never put a real key or address in a script.

## Drawings
Paste `world_draw.js` into the page (global `NTW`), then `NTW.draw(element, kind, options)`; it draws once, at the width the element has then: call it again when the page's width changes (the last script in `build_demo.py` shows how). Kinds: `strip`, `courseMap`, `map` (computers with a path), `ladder` (messages, time downwards, lost packets), `envelopes`, `timebar`, `bytes`. `NTW.place(n)` gives the lesson's part and position. Each function returns a string, so a static script can call it without a browser. Options are described above each function; `demo.html` (from `build_demo.py`) shows one of each. `gen_course.py` copies parts and lessons from `../course.md`. Colours come only from the page template's variables. `node check_draw.mjs <folder>` checks widths, label sizes and overlaps in both themes and takes screenshots.

## What does not run, and what is only played
- No ACME (Pebble): the world's certificates are made directly by its own authority.
- No WebRTC or voice (lesson 14), no browser and no Node: OAuth's browser is curl, cookies are shown with curl; what a browser itself does (CORS, EventSource, its own root store) is not shown here.
- curl speaks HTTP/1.1 and HTTP/2 here; HTTP/3 is asked with the Python package aioquic.
- No IPv6, no DNSSEC.
- The model is scripted, the painter's agent too; no model chooses a tool.
- The world is quiet: no other traffic, no jitter unless a switch adds it. Its times are not those of the internet; its counts are.

## Files
`services/` (one small file per service), `ssh_world.py` and `pki.py` there make keys and certificates anew in every container; `by_hand.py`, `check_world.py`, `build_numbers.py`, `numbers.json`; `versions.txt` (system packages in the image) and `requirements.txt` (Python packages, pinned).

Versions: nginx 1.26.3, curl 8.14.1, OpenSSL 3.5.10, OpenSSH 10.0p2 (Debian deb13u4), Unbound 1.26.3, dig 9.20.30, Python 3.13.5, tcpdump 4.99.5, nftables 1.1.3, Linux 6.8; mcp 2.4.1 (protocol 2026-07-28), a2a-sdk 1.4.1 (A2A 1.0), aioquic 1.10.0, grpcio 1.86.1, websockets 17.4, httpx 0.29.0, h2 4.4.1.
