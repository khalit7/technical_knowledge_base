# Lesson plan: lesson 7, Certificates: who is on the other side?

Prerequisite: lesson 6. Slogan: "A name, a key and a signature you trust." Last lesson of Part 2; next: lesson 8.

**Puzzle.** An impostor on the middle router shows the service's own, genuine certificate. Ana's program refuses at once ("bad signature"). What gave him away?

| Section | One idea | Shown with |
|---|---|---|
| 1 | Signature: one can make it, all can check it | 9, 5 and 69 by hand: "blue" 10, mark 43, back to 10; "pink" 20; then openssl |
| 2 | Certificate: a name, a public half, dates, somebody else's signature | the world's certificate, line by line |
| 3 | Trust store and chain | two certificates sent, 149 authorities on the list; httpx without its variable fails |
| 4 | Four checks: name, date, chain, proof | the copied certificate (puzzle solved); two other tries of the impostor; the stolen key |
| 5 | Four faults, three messages | the real service with four faulty certificates; `openssl s_client` tells the last two apart; live box |
| 6 | Never switch it off | verify=False with an impostor who passes everything on; own authority as the cure |
| 7 | ACME, renewal, lifetimes | from RFC 8555 and the Baseline Requirements, not run |
| 8 | Revocation, and why short lives help more | certificate taken back, curl and Python go on |
| 9 | Mutual TLS | three clients at the app's door |
| 10 | Recap of Part 2 | table, and one skippable problem |

Boundary: key agreement is lesson 6; login of people and programs 15 and 16; SSH's way 20.
