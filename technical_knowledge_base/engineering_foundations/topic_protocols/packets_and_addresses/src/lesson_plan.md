# Lesson 1, Packets and addresses: plan

Question: how does a packet find the other computer? Slogan: each router only knows the next step.
Puzzle: two laptops in two homes have the address 192.168.1.20, ask the same server, and both get their answer. Solved in section 7.
The map comes twice: before the puzzle all computers with owner and job, without the routers' addresses (they would give the puzzle away); in section 4 the three networks with every address, and both routers' tables side by side (reviews, rounds 1 and 2).
Running instance: one ping from Ana's laptop to 203.0.113.10, and its answer.

| # | Core idea | Worked instance | Evidence (lesson1/out) |
|---|---|---|---|
| 1 | The packet | 4,199 bytes in three packets; the label of one ping | label |
| 2 | The address and its network part | four addresses against /24, bit by bit | next_step, arithmetic |
| 3 | The default router | the laptop's two entries; phone direct, server via | next_step |
| 4 | The routing table | three networks, two routers' tables; the router's own answer to the laptop, where two entries fit; the whole way | next_step, lines |
| 5 | The hop limit | a circle of 63 crossings; ping; traceroute; two kinds of stars | circle, seeing |
| 6 | Best effort | ten pings: one lost, one doubled, one overtaken | no_promise |
| 7 | Address translation | two pings with the same number, the router's table | translation, puzzle |
| 8 | IPv6 | what stays and what changes | RFC 8200, RFC 4291 |

After them: the routine of three commands (four faults made on purpose, `routine`).
Tempting wrong ideas: the label holds the way; the packet is addressed to the router; stars mean a broken router; 192.168.1.20 is my address on the internet; no ping means the server is down.
Not here: ports, connections and repair (2), speed (3), names (4), packets that are too big and forgotten connections (5).
Next: lesson 2, TCP: a connection.
