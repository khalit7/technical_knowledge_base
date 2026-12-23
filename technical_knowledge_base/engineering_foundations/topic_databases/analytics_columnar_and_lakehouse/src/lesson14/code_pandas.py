import duckdb, pandas as pd

calls = pd.DataFrame({'model': ['mini', 'large', 'mini'],
                      'tokens': [120, 900, 80]})
totals = duckdb.sql("""
    SELECT model, sum(tokens)::BIGINT AS token_sum
    FROM calls GROUP BY model ORDER BY model
""").df()
print(totals)
