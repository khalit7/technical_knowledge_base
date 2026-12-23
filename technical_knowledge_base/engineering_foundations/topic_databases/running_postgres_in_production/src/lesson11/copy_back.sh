psql -p 55432 -U postgres chat -c "
  COPY (SELECT * FROM messages
        WHERE chat_id IN (SELECT id FROM chats
                          WHERE started_at < '2025-06-01'
                            AND user_id <> 591)) TO STDOUT CSV" > /tmp/lost.csv
psql -p 55411 -U postgres chat -c "COPY messages FROM STDIN CSV" < /tmp/lost.csv
