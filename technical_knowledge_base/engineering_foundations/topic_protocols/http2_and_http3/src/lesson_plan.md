# Plan: lesson 9, HTTP/2 and HTTP/3

Question: why did the same meaning need three formats? Slogan: "Many streams, one connection."

Puzzle: twenty questions at once, model 100 ms each. Six connections of HTTP/1.1: last answer after 0.73 s; HTTP/2 and HTTP/3: 0.19 s. One packet lost: HTTP/2 all 20 late, HTTP/3 one.

Core ideas, one per heading: 1 the waiting line (head-of-line blocking; 4 rounds x 180 ms); 2 same meaning, other form; 3 HTTP/2 frames and HTTP/2 streams (animation a); 4 header compression (byte by byte); 5 flow control (one file stops, the other goes on); 6 the hidden queue in TCP (animation b, puzzle's first half: +80 ms = one trip); 7 HTTP/3 and QUIC (numbering per request, puzzle's second half); 8 opening in one trip, and a connection that survives a new address; 9 ALPN and Alt-Svc; 10 which one you get, and whether it matters for LLM calls.

Honest points: twenty connections of HTTP/1.1 are as fast as HTTP/2 without loss, and one loss there hurts one answer, but by 285 ms (alone on its connection, so TCP's timer). Sharing one connection saves connections, packets and look-ups; it also shares the loss. With httpx a burst of twenty is slower over HTTP/2, because the careful start counts packets per connection.

Live box: 8 to 20 questions, four ways, no loss or one; rule in `parts/45_js_h9_rule.js`, checked against `puzzle` and `sizes`.
Closed: base-16 bytes, timers, API keys in the table. Advanced: frame kinds, tables and secrets, QPACK, ending, limits and attacks, what was given up, QUIC details, finding HTTP/3, one connection and a load balancer.
