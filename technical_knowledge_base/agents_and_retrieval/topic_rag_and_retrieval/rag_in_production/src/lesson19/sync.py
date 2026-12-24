import hashlib

def write_row(db, table, row):
    # Write the row. If this note has a row already, replace it:
    # "excluded" is SQL's name for the new row that found the
    # place taken. Each %s is filled with one value of `row`.
    db.execute(f"""
        INSERT INTO {table} (note, hash, readers, body, vec)
        VALUES (%s, %s, %s, %s, %s)
        ON CONFLICT (note) DO UPDATE SET
          hash = excluded.hash, readers = excluded.readers,
          body = excluded.body, vec = excluded.vec""", row)

def sync(db, embed, model, table="passages"):
    """Make a table of passages agree with the table notes."""
    checklist = dict(db.execute(
        f"SELECT note, hash FROM {table}").fetchall())
    count = {"kept": 0, "computed": 0, "deleted": 0}
    notes = db.execute(
        "SELECT name, title, body, readers FROM notes")
    for name, title, body, readers in notes.fetchall():
        old = checklist.pop(name, None)    # cross the name off
        text = f"{title}. {body}"
        made_from = f"{model}|{readers}|{text}"
        new = hashlib.sha256(made_from.encode()).hexdigest()
        if new == old:
            count["kept"] += 1
            continue
        row = (name, new, readers, text, embed(text))
        write_row(db, table, row)
        count["computed"] += 1
    for name in checklist:                 # gone from the source
        db.execute(                        # %s: filled with name
            f"DELETE FROM {table} WHERE note = %s", (name,))
        count["deleted"] += 1
    return count
