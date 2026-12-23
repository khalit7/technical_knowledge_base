DELETE FROM messages
WHERE chat_id IN (SELECT id FROM chats
                  WHERE started_at < '2025-06-01');
