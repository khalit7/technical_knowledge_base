-- The app's tables (versions v2_postgres and v3). Postgres runs this once, on an empty data directory.
CREATE TABLE users (
  id          bigserial PRIMARY KEY,
  name        text NOT NULL,
  created_at  timestamptz NOT NULL DEFAULT now()
);

-- Credits live in their own table so lesson 2 can show a lost update on one row.
CREATE TABLE credits (
  user_id  bigint PRIMARY KEY REFERENCES users(id),
  balance  integer NOT NULL CHECK (balance >= 0)
);

CREATE TABLE conversations (
  id          bigserial PRIMARY KEY,
  user_id     bigint NOT NULL REFERENCES users(id),
  title       text NOT NULL,
  created_at  timestamptz NOT NULL DEFAULT now()
);
CREATE INDEX conversations_user ON conversations(user_id);

CREATE TABLE messages (
  id               bigserial PRIMARY KEY,
  conversation_id  bigint NOT NULL REFERENCES conversations(id),
  role             text NOT NULL CHECK (role IN ('user', 'assistant')),
  content          text NOT NULL,
  tokens           integer NOT NULL DEFAULT 0,
  created_at       timestamptz NOT NULL DEFAULT now()
);
-- The read path ("the latest 20 messages of a conversation") walks this index backwards.
CREATE INDEX messages_conversation ON messages(conversation_id, id);

-- Idempotency keys (Stripe's scheme): one row per (user, key); the stored response is replayed on a retry.
CREATE TABLE idempotency_keys (
  user_id     bigint NOT NULL REFERENCES users(id),
  key         text NOT NULL,
  response    jsonb,
  created_at  timestamptz NOT NULL DEFAULT now(),
  PRIMARY KEY (user_id, key)
);

-- The outbox (lesson 8): an event written in the same transaction as the data it describes.
CREATE TABLE outbox (
  id            bigserial PRIMARY KEY,
  topic         text NOT NULL,
  payload       jsonb NOT NULL,
  created_at    timestamptz NOT NULL DEFAULT now(),
  published_at  timestamptz
);
CREATE INDEX outbox_unpublished ON outbox(id) WHERE published_at IS NULL;
