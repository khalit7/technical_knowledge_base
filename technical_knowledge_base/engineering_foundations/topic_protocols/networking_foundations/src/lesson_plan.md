# Lesson 2, TCP: a connection: plan

Question: how do you get a complete answer from a network that loses things? Slogan: number it, confirm it, send it again.
Puzzle: a program asks one question over a good line and over a line that loses the question once. Same bytes, no error, 285 ms more. Solved in section 5.
Running instance: Ana's question of 137 bytes to 203.0.113.10, port 80, without encryption, and the answer of 229 bytes.

| # | Core idea | Worked instance | Evidence (lesson2/out) |
|---|---|---|---|
| 1 | Reliable delivery | "What colour is the sky?" in three packets after each of four faults | arithmetic |
| 2 | The port | two tabs, seen at the laptop and at the server | two_tabs |
| 3 | The three-way handshake | the first four packets of the good run | puzzle, small_answers |
| 4 | Sequence numbers and confirmations | bytes 1 to 137; then 4,199 bytes in three packets, by hand | puzzle |
| 5 | The retransmission timer | the lost question; 560 against 840 ms by hand; four other losses | puzzle, longer, small_answers |
| 6 | Fast retransmission | five packets, the second lost; the rule for one or two repeated confirmations; box with eleven cases | five |
| 7 | A line of bytes | two sends; `recv(1024)` and `recv(65536)`; reading until complete | reading, often |
| 8 | Closing | the last packets of the good run; TIME_WAIT in an aside | puzzle, halves, closing |
| 9 | UDP | five messages, the third lost | udp |

After them: `ss` and a capture read row by row (`puzzle`, the run of section 5).
Tempting wrong ideas: TCP makes sure that everything arrives; any request may safely be sent again; UDP is faster; one JSON object per `sendall` is one per `recv`.
Not here: windows, congestion, small writes, speed (3); refused, silent, reset, forgotten (5); encryption (6).
Next: lesson 3, Why a fast line can be slow.
