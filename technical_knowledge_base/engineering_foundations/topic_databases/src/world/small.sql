-- The small tables. Written by by_hand.py; runs unchanged on PostgreSQL and SQLite.
CREATE TABLE users (
  id         INTEGER PRIMARY KEY,
  user_name  TEXT NOT NULL,
  email      TEXT NOT NULL,
  tier       TEXT NOT NULL,                      -- free or pro
  city       TEXT NOT NULL,
  country    TEXT NOT NULL,
  joined_on  DATE NOT NULL
);
CREATE TABLE models (
  id                INTEGER PRIMARY KEY,
  model_name        TEXT NOT NULL,
  credits_per_token INTEGER NOT NULL
);
CREATE TABLE chats (
  id         INTEGER PRIMARY KEY,
  user_id    INTEGER NOT NULL REFERENCES users(id),
  model_id   INTEGER NOT NULL REFERENCES models(id),
  title      TEXT NOT NULL,
  started_at TIMESTAMPTZ NOT NULL
);
CREATE TABLE messages (
  id         INTEGER PRIMARY KEY,
  chat_id    INTEGER NOT NULL REFERENCES chats(id),
  reply_to   INTEGER REFERENCES messages(id),    -- NULL: it opens the chat
  sender     TEXT NOT NULL,                      -- user or assistant
  body       TEXT NOT NULL,
  tokens     INTEGER,                            -- NULL: not counted yet
  sent_at    TIMESTAMPTZ NOT NULL
);
CREATE TABLE credits (
  user_id INTEGER PRIMARY KEY REFERENCES users(id),
  balance INTEGER NOT NULL CHECK (balance >= 0)
);

INSERT INTO users VALUES
  (1, 'Emma', 'emma@example.com', 'pro', 'Berlin', 'Germany', '2026-01-12'),
  (2, 'Karim', 'karim@example.com', 'free', 'Paris', 'France', '2026-01-30'),
  (3, 'Lucia', 'lucia@example.com', 'pro', 'Madrid', 'Spain', '2026-02-14'),
  (4, 'Oskar', 'oskar@example.com', 'free', 'Berlin', 'Germany', '2026-02-27');
INSERT INTO models VALUES
  (1, 'mini', 2),
  (2, 'standard', 5),
  (3, 'large', 20);
INSERT INTO chats VALUES
  (1, 1, 2, 'Cooking rice', '2026-03-02 09:00:00'),
  (2, 1, 3, 'A poem', '2026-03-02 09:05:00'),
  (3, 3, 1, 'Welsh greetings', '2026-03-03 08:30:00'),
  (4, 2, 1, 'Money back', '2026-03-03 10:20:00'),
  (5, 2, 2, 'New chat', '2026-03-03 10:30:00');
INSERT INTO messages VALUES
  (1, 1, NULL, 'user', 'How do I cook rice?', 6, '2026-03-02 09:00:00'),
  (2, 1, 1, 'assistant', 'Rinse it, add two cups of water, simmer for 15 minutes.', 18, '2026-03-02 09:01:00'),
  (3, 2, NULL, 'user', 'Write a poem about rain.', 5, '2026-03-02 09:05:00'),
  (4, 1, 1, 'assistant', 'Use twice as much water as rice and keep the lid on.', 18, '2026-03-02 09:07:00'),
  (5, 3, NULL, 'user', 'How do I say good morning and good night in Welsh?', 14, '2026-03-03 08:30:00'),
  (6, 1, 4, 'user', 'And brown rice?', 4, '2026-03-03 10:15:00'),
  (7, 4, NULL, 'user', 'Can I get my money back?', 12, '2026-03-03 10:20:00'),
  (8, 4, 7, 'assistant', 'Yes. A refund takes about five days.', NULL, '2026-03-03 10:21:00');
INSERT INTO credits VALUES
  (1, 500),
  (2, 90),
  (3, 240),
  (4, 150);
