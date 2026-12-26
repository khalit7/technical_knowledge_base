# Lesson plan: lesson 16, OAuth and "Sign in with"

Prerequisite: lesson 15 (cookies, signed tokens, the five checks, fingerprint); 7 and 8 in a clause. Slogan: "Hand out a small key, not the house." Last lesson of Part 5; next: lesson 17.

**Puzzle.** The chat service wants to read Ana's calendar. She gives it her password: it reads, deletes and locks her out. What could it do, for how long, how does she take it back? (Answer over sections 1 to 8: an access token for reading, 300 s, the permission removed at the login server.)

| Section | One idea | Shown with |
|---|---|---|
| 1 | Delegated access | the same three wishes with a password and with an access token |
| 2 | The four parties | who trusts whom; what is registered |
| 3 | Through the browser, or directly | the proxy's log line with the code in it |
| 4 | The code flow | six steps of one run (animation); error 1: redirect address |
| 5 | state | Ben ties Ana's chat account to his calendar, without and with the check |
| 6 | PKCE and iss | Ben has the code, without and with PKCE (animation); the fingerprint by hand; error 2: invalid_grant; an app with a client secret: the idea, the five moves closed; iss: the idea and the check, the five moves closed |
| 7 | Scope and audience | write: 403; other service: 401; error 3: insufficient_scope; live box |
| 8 | Access and refresh token | ten minutes in real time; a refresh token used twice |
| 9 | The ID token | Party (another app) shows an access token as a login; the kind of a token (promise of lesson 15) |
| 10 | Client credentials, device code | one paragraph each |
| end | Part 5 together | one skippable problem |

Boundary: MCP's profile is lesson 18; passwords and login sessions are lesson 15; permissions of agents and prompt injection are the agents course. The older long texts stay in lesson 15's Advanced tab.
