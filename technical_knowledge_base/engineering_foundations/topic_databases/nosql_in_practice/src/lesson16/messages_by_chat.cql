CREATE TABLE messages_by_chat (
  chat_id int, sent_at timestamp, id int,
  sender text, body text, user_id int,
  PRIMARY KEY ((chat_id), sent_at, id)
) WITH CLUSTERING ORDER BY (sent_at DESC, id DESC);
