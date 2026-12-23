CREATE EXTENSION pg_walinspect;
SELECT pg_current_wal_insert_lsn() AS start \gset
UPDATE credits SET balance = balance - 32 WHERE user_id = 2;
SELECT resource_manager, record_type, record_length, end_lsn
FROM pg_get_wal_records_info(:'start', pg_current_wal_insert_lsn());
