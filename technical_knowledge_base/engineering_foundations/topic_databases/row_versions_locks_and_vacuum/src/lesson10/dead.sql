SELECT relname, n_dead_tup,
       last_autovacuum::time(0) AS last_autovacuum,
       now()::time(0) AS now
FROM pg_stat_user_tables
ORDER BY n_dead_tup DESC LIMIT 1;
