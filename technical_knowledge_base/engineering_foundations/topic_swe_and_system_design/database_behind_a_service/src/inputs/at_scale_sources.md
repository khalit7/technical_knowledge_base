# Sources for the "At scale" boxes (read 2026-12-20)

Quotes as returned by a fetch of each page (some sentences shortened by the fetch tool; marked "..." where cut).

## Discord, "How Discord stores billions of messages" (Stanislav Vishnevskiy, 2017-01-13), verified on the primary source
URL: https://discord.com/blog/how-discord-stores-billions-of-messages
- "Everything on Discord was stored in a single MongoDB replica set"
- "The messages were stored in a MongoDB collection with a single compound index on channel_id and created_at."
- "Around November 2015, we reached 100 million stored messages"
- "the data and the index could no longer fit in RAM and latencies started to become unpredictable"
- "Cassandra partition keys can be compounded, so our new primary key became ((channel_id, bucket), message_id)."
Also in the course world's published.json (discord_billions_2017).

## Stripe, "Online migrations at scale" (Jacqueline Xu, 2017-02-02), verified on the primary source
URL: https://stripe.com/blog/online-migrations
- Four steps: "Dual writing to the existing and new tables to keep them in sync." / "Changing all read paths in our codebase to read from the new table." / "Changing all write paths in our codebase to only write to the new table." / "Removing old data that relies on the outdated data model."
- Stripe has "hundreds of millions of Subscriptions objects."
- "it would take over three years to migrate one hundred million objects" (at one second per object, the post's own hypothetical)
- The post does not say how many records were migrated or how long it took.

## Flexcoin and Poloniex, March 2014 (secondary: PCWorld, Lucian Constantin, 2014-03-05, quoting both companies)
URL: https://www.pcworld.com/article/444202/withdrawal-vulnerabilities-enabled-bitcoin-theft-from-flexcoin-and-poloniex.html
- Flexcoin: the attacker "successfully exploited a flaw in the code which allows transfers between flexcoin users." "By sending thousands of simultaneous requests, the attacker was able to 'move' coins from one user account to another" until the sending account was overdrawn, "before balances were updated."
- Flexcoin lost "896 bitcoins worth around $600,000" from its "hot wallet"; it closed (its own notice: "we are closing our doors immediately", quoted by several outlets).
- Poloniex: "if you place several withdrawals all in practically the same instant" ... "will result in a negative balance, but valid insertions into the database"; the theft was 12.3 percent of the exchange's funds.
- The analysis that names it a race condition (Emin Gun Sirer, hackingdistributed.com, 2014-04-06) did not load on 2026-12-20; the page says only what the companies said.

## Stripe idempotency keys
From the course world's published.json (stripe_idempotency, verified 2026-12-20): keys up to 255 characters, removed after they are at least 24 hours old, a replay returns the first result.

## Not found
No dated, primary-source account of a connection-pool exhaustion with numbers was verified (Fly.io's infra log entry "Database connection exhaustion" gives about 2,000 connections held by background workers but no year on the page); the pools section has no At scale box.

## Re-checked 2026-12-20 (review round 1)
- PCWorld: "The attacks put Flexcoin out of business and cost Poloniex's users 12.3 percent of their bitcoins." (also "stole 12.3 percent of its funds"); the page now says bitcoins.
- Stripe, Online migrations: "We make snapshots of our databases available to our Hadoop cluster"; "We use Scalding to manage our MapReduce jobs"; "Run a large, multi-threaded migration to duplicate these subscriptions with a fleet of processes". The post names no database and no locking; the page keeps only these.
- OWASP Top 10: top10.owasp.org/2025 is "the 2025 version"; Injection is A05:2025 (no release date on the page).

## Re-checked 2026-12-21 (review round 3)

- Flexcoin's own notice, "Flexcoin is shutting down. (March 3 2014)", archived at web.archive.org/web/20140305154222/http://www.flexcoin.com/: "robbed of all coins in the hot wallet. The attacker made off with 896 BTC"; "By sending thousands of simultaneous requests, the attacker was able to "move" coins from one user account to another until the sending account was overdrawn, before balances were updated."; "we are closing our doors immediately."
