SELECT state,
       pg_wal_lsn_diff(pg_current_wal_lsn(), flush_lsn)  AS not_received,
       pg_wal_lsn_diff(pg_current_wal_lsn(), replay_lsn) AS not_repeated
FROM pg_stat_replication;
