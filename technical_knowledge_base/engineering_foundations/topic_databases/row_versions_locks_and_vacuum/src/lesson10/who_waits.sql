SELECT pid, application_name, state, wait_event_type, wait_event,
       pg_blocking_pids(pid) AS waits_for
FROM pg_stat_activity
WHERE application_name LIKE 'request%'
ORDER BY application_name;
