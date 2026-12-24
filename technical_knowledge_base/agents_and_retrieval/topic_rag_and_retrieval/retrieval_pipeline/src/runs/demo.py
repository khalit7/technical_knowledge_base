"""The example printed under rrf() on the page; build_lesson.py runs it for the printed output. The two lists are the tiny library's (extras.json, birth-weight)."""
from fuse import rrf
# --- one

words = ["placenta", "menopause", "men", "jail",
         "newborn", "needs", "gut"]
meaning = ["menopause", "placenta", "newborn", "twins",
           "gut", "men", "needs", "jail"]
for name, points in rrf([words, meaning])[:3]:
    print(name, round(points, 5))
# --- two
