import duckdb

print(duckdb.sql("""
    SELECT sender, count(*) AS message_count, sum(tokens) AS token_sum
    FROM 'messages.parquet'
    GROUP BY sender ORDER BY sender
"""))
