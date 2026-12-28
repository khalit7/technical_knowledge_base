"""Lesson 5, section 3: memory of the printed code's dictionary (40-character hex hash -> doc id) for 235,787 pages,
measured with tracemalloc on random hashes; writes lesson/out/l5_dictmem.json. usage: python3 l5_dictmem.py"""
import hashlib, json, os, tracemalloc
n = 235787; tracemalloc.start()
d = {hashlib.sha1(str(i).encode()).hexdigest(): 1000000 + i for i in range(n)}
cur, _ = tracemalloc.get_traced_memory()
out = {"n": n, "dict_bytes": cur, "digest_bytes": n * 20}
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "out", "l5_dictmem.json"), "w")); print(out)
