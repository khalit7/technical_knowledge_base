import psycopg
from sentence_transformers import SentenceTransformer

model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")

def vector(text):   # 384 numbers, as '[0.01, -0.07, ...]'
    v = model.encode(text, normalize_embeddings=True)
    return str(v.tolist())

with psycopg.connect("dbname=chat") as db:
    for id, body in db.execute("SELECT id, body FROM inbox").fetchall():
        db.execute("UPDATE inbox SET embedding = %s WHERE id = %s",
                   [vector(body), id])

    v = vector("refund")
    for row in db.execute("""
            SELECT id, round((embedding <=> %s)::numeric, 3) AS distance, body
            FROM inbox ORDER BY embedding <=> %s LIMIT 3""", [v, v]):
        print(*row)
