CREATE TABLE outbox (             -- once, not for each request
  id        INTEGER PRIMARY KEY,
  recipient TEXT NOT NULL,
  body      TEXT NOT NULL,
  sent_at   TIMESTAMPTZ           -- NULL: not sent yet
);

BEGIN;
UPDATE credits SET balance = balance - 50
WHERE user_id = 2 AND balance >= 50;    -- UPDATE 0: ROLLBACK, stop
INSERT INTO outbox (id, recipient, body)
VALUES (1, 'karim@example.com', 'You used 50 credits.');
COMMIT;
