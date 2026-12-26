# Protocols: course plan

Approved by Khalid on 2026-12-26 ("yes, go ahead with the protocols course").

Level: from zero. Goals: build, internals, debug, interviews. Way of working: one approval, then build, review and publish autonomously. No graphics card, no sudo, no paid API.
World: one question, "What colour is the sky?", sent from a laptop to a chat service, chat.test, and answered word by word. Everything on the way is a container on this machine: laptop, home router, name server, front proxy, app, stand-in for the model, login server, tool server. The network between them has a set delay (40 ms each way) and can lose, delay or cut packets on command, so every experiment can be repeated. Each lesson adds the next piece and shows the real bytes.

| # | Page | Question | World stage | Slogan | Path |
|---|---|---|---|---|---|
| Part 1 | From one computer to another | | | | |
| 0 | Topic: protocols (root, rebuilt) | What happens between Send and the first word? | the whole trip once, timed in parts | Every agreement costs a trip or saves one. | core |
| 1 | Packets and addresses (new) | How does a packet find the other computer? | laptop, router, server; ping, traceroute | Each router only knows the next step. | core |
| 2 | TCP: a connection (networking_foundations, rebuilt) | How do you get a complete answer from a network that loses things? | the question, with one packet lost | Number it, confirm it, send it again. | core |
| 3 | Why a fast line can be slow (new) | Why does a big file crawl on a fast line? | a model file at 80 ms, with small and large windows | One window per round trip. | core |
| 4 | DNS (dns, rebuilt) | Who knows the address behind a name? | chat.test looked up, moved, and still found at the old place | An answer lives until its time runs out. | core |
| 5 | When a connection breaks (new) | Refused, timed out, reset or hanging: what is the difference? | four broken trips, one cause each | Silence and "no" are different answers. | core |
| Part 2 | Keep it private | | | | |
| 6 | TLS: a secret agreed in public (tls_and_certificates, rebuilt) | How do two strangers agree on an encryption key while others listen? | the same question, read by a listener before and after | Agree on a key without sending it. | core |
| 7 | Certificates (new) | How do you know who is on the other side? | an own certificate authority; an expired, a wrong and an incomplete certificate | A name, a key and a signature you trust. | core |
| Part 3 | Ask and answer | | | | |
| 8 | HTTP: a request and its answer (http, rebuilt) | What does a request say? | the question typed by hand into a connection | Method, path, headers, body. | core |
| 9 | HTTP/2 and HTTP/3 (new) | Why did the same meaning need three formats? | twenty questions at once, with and without loss | Many streams, one connection. | core |
| 10 | Proxies, timeouts and retries (new) | Who hangs up while the model is still thinking? | a 90-second answer behind a 60-second proxy | The first limit to run out ends the call. | core |
| 11 | Designing an API (service_apis, rebuilt) | How do you offer a service that others can use without asking you? | the chat service's own API; the same payment sent twice | Same request twice, one effect. | core |
| 12 | gRPC (new) | How do services talk to each other inside? | app to model: the bytes, a deadline, three copies with one doing all the work | One contract, small bytes, one deadline. | core |
| Part 4 | While it is still being written | | | | |
| 13 | Streaming an answer (streaming_and_real_time, rebuilt) | How does each word arrive as it is written? | the answer as events; cut in the middle, then resumed | One answer that has not ended yet. | core |
| 14 | Both sides speak: WebSockets, webhooks and voice (new) | What if the server has something to say first? | Stop pressed in mid-answer; a job that reports back | Pick by who speaks first. | core |
| Part 5 | Who may do this? | | | | |
| 15 | Keys, sessions and tokens (auth, rebuilt) | How does the server know it is you? | the chat service with a key, a cookie and a signed token | Look it up, or check the signature. | core |
| 16 | OAuth and "Sign in with" (new) | How does an app act for you without your password? | a calendar app that may read, not write | Hand out a small key, not the house. | core |
| Part 6 | Agents | | | | |
| 17 | MCP: tools over a protocol (mcp, rebuilt) | How does a model use a tool it has never seen? | your own tool server and client, every message shown | Ask what it can do, then call it. | core |
| 18 | MCP over the internet (new) | What changes when the tool server belongs to someone else? | the same server, remote, with a login; a token for the wrong server | Check who it was issued for. | wider |
| 19 | Agent to agent (agent_to_agent_and_beyond, rebuilt) | How do you hand a whole task to someone else's agent? | a task that takes minutes and asks a question back | A task has a state; a call has an answer. | wider |
| Part 7 | Your own way in, and the map | | | | |
| 20 | SSH (ssh, rebuilt) | How do you log in to a machine without a password crossing the line? | laptop to a server through a jump host | The key stays; only a signature travels. | core |
| 21 | SSH for clusters (new) | How do you work on a machine you cannot reach directly? | a notebook through a tunnel, a large copy, a dropped session | One login, many channels. | wider |
| 22 | Protocols: the map (new, read last) | It does not work: which layer is it? | one broken trip after another, found from the outside in | Name, connection, key, request, permission. | core |

23 pages: 0 to 22; 20 core, 3 wider (18, 19, 21). Eleven old pages rebuilt, twelve new.

## Why split
The ten old child pages take 38 to 52 minutes each, plus closed details, and hold two or three subjects. The course limit is 33 minutes for the main line. Networking becomes 1, 2, 3, 5; TLS 6, 7; HTTP 8, 9, 10; service APIs 11, 12; streaming 13, 14; auth 15, 16; MCP 17, 18; SSH 20, 21; DNS and agent to agent stay one page each, with the rest in Advanced.

## Old pages and links
- Folders and page ids stay. 160 links from other topics lead here (service_apis 37, mcp 27, root 19, http 16, streaming 16, networking 14, auth 9, A2A 8, TLS 8, SSH 5, DNS 1), 29 name a section: corrected, or handed over as notes where the other session owns the page.
- Old Reading tabs become Advanced tabs, ids kept. Root tools: On the wire goes to 8, Failure lab to 22, Protocol atlas to 22; SSH's Error decoder stays with 20.
- The old captures come from a Mac in October 2026. The lessons' numbers are measured again on the container network; old numbers stay in Advanced, labelled.
- Everything dated (MCP and A2A versions, certificate lifetimes, provider APIs, post-quantum support, agent payments) is checked against its primary source again.

## Where this course stops (link, never teach again)
- SWE and system design: building the backend, queues, rate limiter algorithms, circuit breakers, load balancing as a system. Here: what goes over the line.
- AI agents: the loop, tool design, permissions, prompt injection (lesson 11). Here: MCP and A2A as protocols. Its lesson plan has no MCP lesson.
- Operating systems: sockets and epoll inside the kernel. Hardware and ML infra: InfiniBand and RDMA. LLM serving: what the model does before the first token.
- No course here owns the mathematics behind keys: lesson 6 teaches a small key agreement with small whole numbers on its own, the rest in a closed aside.

## Names that would collide
token: "word piece" for the model's, "access token" for login; stream: "HTTP/2 stream" against "streamed answer"; session: login session, SSH session, never alone; key: "API key", "encryption key", "SSH key", always in full; frame, packet, record: one meaning each, defined where they first appear.

## Order
One after the other to 5. 6: 2; 7: 6; 8: 2; 9: 8, 6; 10: 8, 5; 11: 8; 12: 9, 11; 13: 8; 14: 13; 15: 8; 16: 15, 7; 17: 8; 18: 17, 16; 19: 17, 13; 20: 6; 21: 20; 22: all core lessons.

## Tested on 2026-12-26 (~/kb_data/protocols/probe)
In a container without internet: delay with netem, capture with tcpdump, nginx 1.30.9, curl 8.24, OpenSSL 3.5.10 with X25519MLKEM768, OpenSSH 10.6. With 40 ms each way: TCP ready at 160 ms (80 ms of it a refused try over IPv6), TLS at 243 ms, first byte at 323 ms; the same for HTTP/1.1 and HTTP/2. Not tested: HTTP/3 (this curl cannot; needs a Python client), voice over WebRTC.
