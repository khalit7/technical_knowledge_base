# Lesson plan: lesson 15, Keys, sessions and tokens

Prerequisite: lesson 8 (6 and 7 in a clause). Slogan: "Look it up, or check the signature." First lesson of Part 5; next: lesson 16.

**Puzzle.** Ana logs out. Her old cookie is refused at once; the signed token she got a minute earlier still works, at the same service. A bug? (No: the cookie is looked up, the token is only checked. Section 7.)

| Section | One idea | Shown with |
|---|---|---|
| 1 | Two questions: who is it, may they; 401, 403, 404 | five requests, five statuses |
| 2 | API key: looked up by its fingerprint | right key, one letter wrong; sha256sum |
| 3 | A leaked key: where, and the first five minutes | nginx's log with the key in the address and in a header; revoking |
| 4 | Cookie and login session | the run's Set-Cookie, attribute by attribute; http with a Secure cookie |
| 5 | CSRF and SameSite | a foreign form; curl plays the browser with and without the cookie |
| 6 | Signed token: read it, change it, let it run out | four characters by hand; a script; two refusals |
| 7 | Look it up, or check | the puzzle over time; two copies of the service; short token plus long login |
| 8 | What the checker must check | eight tokens, one fault each; a careless checker; live box with 64 tokens |

Browser behaviour (SameSite, HttpOnly) is measured with Chromium (lesson15/browser.mjs); Firefox and Safari come from MDN. curl shows what the service makes of a request with and without the cookie.
Boundary: mTLS is lesson 7; acting for somebody else is lesson 16; storing passwords and permissions is "Building a backend API"; prompt injection is the agents course.
Decisions are listed in README.md, "Rebuilt as lesson 15".
