-- who holds the border? the longest open transaction first
SELECT pid, application_name,
       (now() - xact_start)::interval(0) AS open_for,
       backend_xid, backend_xmin
FROM pg_stat_activity
WHERE datname = current_database()
  AND (backend_xid IS NOT NULL OR backend_xmin IS NOT NULL)
  AND pid <> pg_backend_pid()           -- not this session
ORDER BY xact_start;
