-- The seeded world: 10,000 users with 1,000 credits each, 10 conversations per user (100,000), 6 messages per
-- conversation (600,000), alternating user and assistant. Deterministic: conversation c belongs to user (c - 1) / 10 + 1,
-- so a load generator can pick a conversation and compute its owner's token without asking the database.
INSERT INTO users (id, name) SELECT g, 'user-' || g FROM generate_series(1, 10000) g;
INSERT INTO credits (user_id, balance) SELECT g, 1000 FROM generate_series(1, 10000) g;
INSERT INTO conversations (id, user_id, title)
  SELECT g, (g - 1) / 10 + 1, 'conversation ' || g FROM generate_series(1, 100000) g;
INSERT INTO messages (conversation_id, role, content, tokens)
  SELECT c, CASE WHEN k % 2 = 1 THEN 'user' ELSE 'assistant' END,
         CASE WHEN k % 2 = 1 THEN 'Question ' || k || ' in conversation ' || c || ': how do I make this faster?'
              ELSE 'Answer ' || k || ': measure first, then change one thing at a time and measure again.' END,
         CASE WHEN k % 2 = 1 THEN 14 ELSE 18 END
  FROM generate_series(1, 100000) c, generate_series(1, 6) k
  ORDER BY c, k;
SELECT setval('users_id_seq', 10000), setval('conversations_id_seq', 100000);
ANALYZE;
