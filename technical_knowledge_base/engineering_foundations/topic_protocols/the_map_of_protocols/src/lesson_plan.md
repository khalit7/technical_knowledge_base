# Plan: lesson 22, Protocols: the map

Question: "it does not work": which layer is it? Slogan: "Name, connection, key, request, permission."

Puzzle: Ana's program says "It does not work." on five days; five different places are broken. In which order do you look, so that each check excludes the most? The reader tries it in the live box first (recorded output of all nine checks on all five days); section 2 solves it.

Core ideas, one per heading: 1 the order (each step stands on the ones before; the whole question once with `curl -v`, then the step's own command, then one step back); 2 from the message to the cause, five days, each with its wrong first guess (Monday firewall, Tuesday access token, Wednesday old address behind a "refused", Thursday missing intermediate, Friday the proxy's 60 s); 3 who says it (form, header or name, time); 4 slow, not broken (curl's times, eight symptoms); 5 the list of trips; 6 which way, by who speaks first; 7 which proof (sent itself or only a signature; looked up or checked alone).

Nothing new is taught beyond the order. Every number comes from a run of this lesson or from the lesson that it links to.
Boundary: the services behind the line (queues, rate limiters, load balancing) belong to software engineering; tools and prompt injection to the agents course; sockets and epoll to operating systems.
Moved here from the topic root: the Failure lab and the Protocol atlas.
Last lesson of Part 7: recap of 20 to 22 and one skippable problem, done by hand.
