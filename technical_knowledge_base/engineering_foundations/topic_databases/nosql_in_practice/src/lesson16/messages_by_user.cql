CREATE TABLE messages_by_user (
  user_id int, sent_at timestamp, id int,
  chat_id int, body text,
  PRIMARY KEY ((user_id), sent_at, id)
) WITH CLUSTERING ORDER BY (sent_at DESC, id DESC);
