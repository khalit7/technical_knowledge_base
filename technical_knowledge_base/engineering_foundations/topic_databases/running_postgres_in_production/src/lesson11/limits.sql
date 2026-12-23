ALTER ROLE app SET lock_timeout = '2s';
ALTER ROLE app SET statement_timeout = '5s';
ALTER ROLE app SET idle_in_transaction_session_timeout = '10s';
ALTER ROLE app SET transaction_timeout = '30s';
