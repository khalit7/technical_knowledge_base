# Plan: lesson 12, gRPC: calls between services

Question: how do services talk to each other inside? Slogan: "One contract, small bytes, one deadline."

Puzzle: the model runs in three copies, four questions at a time each. Twelve questions at once: one copy answers all twelve in 1,205 ms, two are idle, no error in any log. Solved in section 7.

Core ideas, one per heading: 1 remote procedure call from a contract; 2 protobuf (0a 17, 25 bytes against 38; text saves nothing, numbers a lot); 3 field numbers (skipped, default, one wrong change); 4 one call on the wire (POST, five bytes, result in trailers; by hand with curl in a closed box); 5 many messages in one answer; 6 the deadline (270 ms: two pieces; 430 - 100 = 330: three pieces, animation a); 7 balancing per call (animation b, puzzle solved, three remedies); 8 when to use it, five results, three errors.

Boundary: public APIs are lesson 11, HTTP/2 lesson 9, retries lesson 10, load balancing as a subject and fleets of models in their own courses. Lesson 12 closes Part 3: a table of its five lessons and one skippable problem.

Live box: a text, a number and its field number, byte by byte, read with the older contract. Rule in `parts/45_js_h12_rule.js`.
Closed: the server's program, numbers above 127, was 0 sent, why the time left and not a clock time. Advanced: only what was measured anew, with links to sections 8 to 14 of Service APIs.
