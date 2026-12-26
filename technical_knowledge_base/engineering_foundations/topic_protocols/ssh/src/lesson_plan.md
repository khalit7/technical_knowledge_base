# Lesson plan: lesson 20, SSH: logging in without sending a secret

Prerequisites: lesson 6, and section 1 of lesson 7. Slogan: "The key stays; only a signature travels." First lesson of Part 7; next: lesson 21, SSH for clusters.

**Puzzle.** The machine keeps Ana's public half in a file that anybody may read. A stranger copies it: can he log in as Ana? And a false machine that she logged in to: can it log in as her at the real one? Twice no (section 4).

| Section | One idea | Shown with |
|---|---|---|
| 1 | A login has five steps, with two proofs | the login of before, read on the middle router; `ssh jump hostname`; animation |
| 2 | Encryption comes before any name | six things searched in the packets on the middle router |
| 3 | Host key: remember it, compare the first time, ask when it changes | three answers to the first question; the same warning for a rebuilt and a false machine; the check switched off |
| 4 | The signature covers the number of this conversation | two signed texts side by side; the toy of lesson 7; the old signature refused; the password that was enough |
| 5 | Make, place and lock an SSH key | ssh-keygen, ssh-copy-id, passphrase, key agent; what each command changed |
| 6 | ProxyJump, not agent forwarding | bytes on the jump host; its administrator with `-J` and with `-A`; live box (32 runs) |
| 7 | The config file, line by line | seven other keys; first value wins; `ssh -G` |
| 8 | One refusal, four causes | client, `-v` and the machine's log side by side; one case solved; file rights |
| 9 | 11 trips until the output | the laptop's packets; without the two waits; through the jump host |

Boundary: tunnels, copying, one login kept open, tmux and certificates for many machines are lesson 21; how a signature works is lesson 7. Agent forwarding in depth, post-quantum methods and the rest of the older page are in Advanced.
