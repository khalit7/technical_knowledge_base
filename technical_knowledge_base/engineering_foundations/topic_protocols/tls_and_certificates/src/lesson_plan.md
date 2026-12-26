# Lesson 6, TLS: a secret agreed in public: plan

Opens Part 2, Keep it private. Question: how do two strangers agree on a key while others listen? Slogan: agree on a key without sending it.
Puzzle: a listener records every byte from the first on. The question and the answer are not in the recording, the name is. With the laptop's keys all of it opens. So how did both sides get keys that were never sent, and why is the name open? Solved in sections 3, 4 and 10.
Running instance: Ana's question about the sky over https, recorded on the middle router; the toy numbers 19 and 10, secrets 3 and 4, sent 12 and 6, shared 7.

| # | Core idea | Worked instance | Evidence (lesson6/out) |
|---|---|---|---|
| 1 | Three goals | plain http read, and "blue" turned into "pink" without an error | listen, change |
| 2 | Symmetric encryption | W, key 7, P and back | work (AES speed), arithmetic |
| 3 | Key agreement | every multiplication, both ways; a small Python program | work, arithmetic |
| 4 | Easy forwards, hard backwards | four steps from the toy to the real method: three tries; 11 = 8 + 2 + 1 tens; one table from 5 bits (measured) to 128 bits (calculated); the curve | work |
| 5 | Forward secrecy | service A and B, Friday's stolen 4; two recordings, two sets of keys | fresh |
| 6 | The tag | "20" becomes "60"; one bit in a real record refused | change, shared |
| 7 | The TLS handshake | the two moments when a side has the key (120 and 160 ms); the recording, only the rows that the text explains | listen |
| 8 | Resumption, 0-RTT | three visits; 20 credits bought once, repeated twice | second |
| 9 | Post-quantum | locking with a public half (padlock) before its use; the hello with and without ML-KEM | sizes |
| 10 | What stays visible | four things; the sizes of five word pieces | listen, visible |

Tempting wrong ideas: the key is sent, only encrypted; encrypted means unchangeable; https hides whom I talk to; resumption saves a trip; quantum computers are a problem of the future only.
Not here: who the other side is (7), requests (8), login (15, 16). The warning stands in section 3: an agreed key with the wrong partner is worth nothing.
Next: lesson 7, Certificates.
