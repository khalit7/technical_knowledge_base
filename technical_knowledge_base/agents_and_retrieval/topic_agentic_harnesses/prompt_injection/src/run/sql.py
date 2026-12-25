"""Glued text and a separate value, with an ordinary name. sqlite3 is part of Python."""
import sqlite3
db = sqlite3.connect(":memory:")
db.execute("create table members (name text, points int)")
db.execute("insert into members values (?, ?)", ("O'Brien", 180))
name = "O'Brien"

try:                                     # 1. glued into one text
    db.execute("select points from members where name = '" + name + "'")
except sqlite3.OperationalError as err:
    print("glued:   ", err)

row = db.execute("select points from members where name = ?", (name,))
print("separate:", row.fetchone()[0])    # 2. the value travels apart
