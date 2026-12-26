# Plan: lesson 14, Both sides speak: WebSockets, webhooks and voice

Question: what if the server has something to say first? Slogan: "Pick by who speaks first."

Puzzle: the news "answer finished" comes again and again. Nobody attacks, the sender is right. The receiver worked 8 s before it answered, the sender waits 5 s; and it did not remember the number of the message. Solved in section 7.

Core ideas, one per heading: 1 who speaks first (three needs); 2 the WebSocket upgrade (101, Accept, Origin); 3 messages in both directions (frames, Stop with word 7 on its way, animation a); 4 what you take on (no status, signs of life, after a break, one copy); 5 the webhook (roles change, 202, POST /hook, an address from a stranger); 6 the signature (number, time, body, secret; seven messages); 7 twice, late, out of order (animation b, puzzle solved); 8 voice (late sound is worth nothing; 50 small packets a second over TCP and UDP).

Boundary: events are lesson 13; signatures as a subject 7 and 15; queues and "at least once" in the software engineering course; the older, longer treatment stands in lesson 13's Advanced tab, sections 6 to 10, and Service APIs' section 6.

Live box: a webhook receiver; signature computed in the page (`parts/45_js_h14_rule.js`), checked against Python and against the message recorded in the world.
Not measured: real voice, WebRTC, a real provider's webhooks (their rules are quoted with source and date).
Lesson 14 closes Part 4: recap of 13 and 14 and one skippable problem.
