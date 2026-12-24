# dollars per million tokens, 24 December 2026: read, written
PRICE = {"Haiku 5.5": (0.10, 0.50), "Sonnet 5.6": (2.00, 10.00),
         "Opus 5.6": (4.00, 20.00)}
RERANK = 0.05                 # a hosted reranker
READ, WRITTEN, RERANKED = 1192, 61, 3736   # tokens per answer

print("tokens as wren's tokenizer counts them")
print("1,000 answers  reading  writing  reranking    all")
for name, (p_in, p_out) in PRICE.items():
    a, b = READ * p_in / 1000, WRITTEN * p_out / 1000
    c = RERANKED * RERANK / 1000
    print(f"{name:13} {a:8.2f} {b:8.2f} {c:10.2f} {a + b + c:6.2f}")
