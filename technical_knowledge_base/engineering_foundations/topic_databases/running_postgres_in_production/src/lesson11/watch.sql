SELECT
  (SELECT failed_count FROM pg_stat_archiver)                       AS archive_failures,
  (SELECT now() - last_archived_time FROM pg_stat_archiver)         AS last_archived,
  (SELECT count(*) FROM pg_stat_replication)                        AS standbys,
  (SELECT max(pg_wal_lsn_diff(pg_current_wal_lsn(), flush_lsn))
     FROM pg_stat_replication)                                      AS not_received,
  (SELECT count(*) FROM pg_stat_activity
     WHERE backend_type = 'client backend')                         AS connections,
  (SELECT max(now() - xact_start) FROM pg_stat_activity
     WHERE pid <> pg_backend_pid() AND state <> 'idle')             AS oldest_transaction,
  (SELECT count(*) FROM pg_stat_activity
     WHERE cardinality(pg_blocking_pids(pid)) > 0)                  AS sessions_that_wait,
  (SELECT sum(size) FROM pg_ls_waldir())                            AS log_on_disk,
  (SELECT max(age(datfrozenxid)) FROM pg_database)                  AS transaction_age;
