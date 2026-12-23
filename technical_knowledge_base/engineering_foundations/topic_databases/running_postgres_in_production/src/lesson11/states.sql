SELECT state, count(*) AS connections
FROM pg_stat_activity
WHERE usename = 'app'
GROUP BY state;
