\set ON_ERROR_STOP on
SET lock_timeout = '2s';
ALTER TABLE messages_by_month
  DETACH PARTITION messages_2025_03 CONCURRENTLY;
\copy messages_2025_03 TO 'messages_2025_03.csv' (FORMAT csv)
DROP TABLE messages_2025_03;   -- the rows are now only in the file
