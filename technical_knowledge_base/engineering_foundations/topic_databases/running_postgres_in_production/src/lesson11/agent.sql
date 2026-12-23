CREATE ROLE agent LOGIN;
GRANT SELECT ON users, chats, messages TO agent;
GRANT INSERT ON messages TO agent;
ALTER ROLE agent SET statement_timeout = '5s';
ALTER ROLE agent SET transaction_timeout = '10s';
