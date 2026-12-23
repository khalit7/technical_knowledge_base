\set ON_ERROR_STOP on
CREATE UNIQUE INDEX CONCURRENTLY messages_id_time ON messages (id, sent_at);
SET lock_timeout = '2s';
ALTER TABLE messages ADD CONSTRAINT until_june
  CHECK (sent_at < '2026-06-01') NOT VALID;            -- from now on
ALTER TABLE messages VALIDATE CONSTRAINT until_june;   -- reads the old rows
BEGIN;
LOCK TABLE chats IN SHARE ROW EXCLUSIVE MODE;   -- in the order the program uses
LOCK TABLE messages IN ACCESS EXCLUSIVE MODE;
ALTER TABLE messages DROP CONSTRAINT messages_reply_to_fkey;
ALTER TABLE messages DROP CONSTRAINT messages_pkey;
ALTER TABLE messages ADD PRIMARY KEY USING INDEX messages_id_time;
ALTER TABLE messages RENAME TO messages_old;
CREATE TABLE messages (LIKE messages_old, PRIMARY KEY (id, sent_at),
  FOREIGN KEY (chat_id) REFERENCES chats(id)) PARTITION BY RANGE (sent_at);
CREATE INDEX ON messages (chat_id);
ALTER TABLE messages ATTACH PARTITION messages_old
  FOR VALUES FROM (MINVALUE) TO ('2026-06-01');
CREATE TABLE messages_2026_06 PARTITION OF messages
  FOR VALUES FROM ('2026-06-01') TO ('2026-07-01');
COMMIT;
