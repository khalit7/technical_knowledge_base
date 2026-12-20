#!/bin/sh
# Runs once on the primary's first start, before the schema: a role the replica connects as, and a pg_hba line for it.
set -e
psql -v ON_ERROR_STOP=1 -U app -d app -c "CREATE ROLE repl WITH REPLICATION LOGIN PASSWORD 'repl';"
echo "host replication repl all scram-sha-256" >> "$PGDATA/pg_hba.conf"
