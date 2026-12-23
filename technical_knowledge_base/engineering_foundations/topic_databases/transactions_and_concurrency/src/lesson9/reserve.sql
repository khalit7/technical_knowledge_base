CREATE TABLE reservations (       -- once, not for each request
  id         INTEGER PRIMARY KEY,
  user_id    INTEGER NOT NULL REFERENCES users(id),
  credits    INTEGER NOT NULL,
  state      TEXT NOT NULL,       -- open, settled or refunded
  created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

BEGIN;                            -- 1. reserve 40
UPDATE credits SET balance = balance - 40
WHERE user_id = 2 AND balance >= 40;    -- UPDATE 0: ROLLBACK, stop
INSERT INTO reservations (id, user_id, credits, state)
VALUES (1, 2, 40, 'open');
COMMIT;

-- the model answers: 16 tokens, 32 credits
-- (no transaction is open meanwhile)

BEGIN;                            -- 2. settle: 40 - 32 = 8 back
UPDATE reservations SET state = 'settled'
WHERE id = 1 AND state = 'open';        -- UPDATE 0: ROLLBACK, stop
UPDATE credits SET balance = balance + 8 WHERE user_id = 2;
INSERT INTO messages
  (id, chat_id, reply_to, sender, body, tokens, sent_at)
VALUES (9, 4, 7, 'assistant',
  'Yes. Open Settings and press Refund. It takes about five days.',
  16, '2026-03-03 10:25:00');
COMMIT;
