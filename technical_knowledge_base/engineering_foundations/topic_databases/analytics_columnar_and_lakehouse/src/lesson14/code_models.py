import duckdb

print(duckdb.sql("""
    SELECT o.model_name, count(*) AS message_count, sum(m.tokens) AS token_sum
    FROM 'messages.parquet' AS m
    JOIN 'chats.parquet'    AS c ON c.id = m.chat_id
    JOIN 'models.parquet'   AS o ON o.id = c.model_id
    GROUP BY o.model_name ORDER BY token_sum DESC
"""))
