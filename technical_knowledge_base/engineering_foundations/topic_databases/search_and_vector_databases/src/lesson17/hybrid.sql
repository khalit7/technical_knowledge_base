WITH by_words AS (      -- step 1
  SELECT id, ROW_NUMBER() OVER (
    ORDER BY ts_rank(to_tsvector('english', body), query) DESC, id
  ) AS place
  FROM inbox, websearch_to_tsquery('english', $1) AS query
  WHERE to_tsvector('english', body) @@ query
    -- AND user_id = $3
  ORDER BY place LIMIT 50
), nearest AS (         -- step 2
  SELECT id, embedding <=> $2 AS distance
  FROM inbox
  -- WHERE user_id = $3
  ORDER BY embedding <=> $2 LIMIT 50
), by_meaning AS (
  SELECT id, ROW_NUMBER() OVER (ORDER BY distance, id) AS place
  FROM nearest
)
SELECT id,              -- step 3
       by_words.place AS words, by_meaning.place AS meaning,
       COALESCE(1.0 / (60 + by_words.place), 0)
         + COALESCE(1.0 / (60 + by_meaning.place), 0) AS score
FROM by_words FULL JOIN by_meaning USING (id)  -- the same id in both
ORDER BY score DESC, id LIMIT 10;
