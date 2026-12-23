CREATE TABLE messages_by_month (
  id       INTEGER NOT NULL,
  chat_id  INTEGER NOT NULL REFERENCES chats(id),
  reply_to INTEGER,
  sender   TEXT NOT NULL,
  body     TEXT NOT NULL,
  tokens   INTEGER,
  sent_at  TIMESTAMPTZ NOT NULL,
  PRIMARY KEY (id, sent_at)
) PARTITION BY RANGE (sent_at);

CREATE INDEX ON messages_by_month (chat_id);

CREATE TABLE messages_2026_01 PARTITION OF messages_by_month
  FOR VALUES FROM ('2026-01-01') TO ('2026-02-01');
CREATE TABLE messages_2026_02 PARTITION OF messages_by_month
  FOR VALUES FROM ('2026-02-01') TO ('2026-03-01');
