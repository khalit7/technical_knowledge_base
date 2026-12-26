# Lesson 0 (Topic: protocols, the course root): the plan

2026-12-26. Course plan: `course.md` (row 0); world: `world/README.md`. Numbers: `lesson0/l0.json` (`lesson0/l0_runs.py`, kept by `lesson0/keep.py`), `world/by_hand.py`, `world/out`.

## Opening
First page of the subject; needs Python and nothing about networks. Question: what happens between Send and the first word? Puzzle: the model needs 200 ms, Ana waits 525 ms, and for the same question again 281 ms. Slogan (section 8, not before): every agreement costs a trip or saves one.
Core ideas (9): protocol, name lookup (DNS), connection (TCP), encryption (TLS), request (HTTP), streamed answer, counting trips, connection reuse, layers.

## Sections (question; instance; what is stated)
1. **Protocol**: four bytes, 80 79 83 84, are "POST" or 1,347,375,956. An agreement: who sends what, when, in which form.
   Then, unnumbered: the computers of this story, one picture and who can read the question.
2. **Name lookup**: chat.test to 203.0.113.10; "trip" defined, 80 ms; clock at 80.
3. **Connection**: what both ends remember; port 443; clock at 160.
4. **Encryption**: the first 26 bytes with and without TLS; two parts sent, one encryption key calculated; the server proves its name with a certificate (signing only in an aside); clock at 240.
5. **Request**: 137 bytes, part by part; there at 280.
6. **Streamed answer**: 200 OK at 320, before any word; five word pieces, 520 to 720; the end comes no sooner.
7. **Counting trips**: stepped ladder; 4 x 80 + 200 = 520 against 525; wrong idea: a faster line.
8. **Connection reuse**: 1 x 80 + 200 = 280 against 281; an agreement that saves trips; keep one client object.
9. **Layers**: 137 + 22 + 32 + 20 + 14 = 225 bytes, opened from outside in.
10. **What can go wrong**: three failures (not found, no reply, a reply but an error), four more in an aside; an error says where it was noticed.
Then summary, four interview questions, course map (built by `lesson0/make_static.mjs` from one list).

## Departures from the brief, with the reason
- Path step 7 is two sections: the sum and the reuse are two ideas.
- The ladder of a section repeats the earlier trips in grey, so that the clock never starts from an empty drawing.
- The page's program asks for a streamed answer (151 bytes); sections 5 and 9 take the request without it (137 bytes), which is the one the world's by-hand table counts. Section 6 names the 14 bytes between them.

## Not in the main line
Third TCP message, what stays visible with TLS, how a certificate is checked, why light limits a trip: closed asides. Windows, resumption, caching: lessons 3, 4, 6.

## Advanced tab
The old Reading tab, whole, with its ids and section numbers. On the wire goes to lesson 8, Failure lab and Protocol atlas to lesson 22, later.
