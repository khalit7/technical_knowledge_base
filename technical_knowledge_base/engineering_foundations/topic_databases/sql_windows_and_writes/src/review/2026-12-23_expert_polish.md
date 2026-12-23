# Lesson 2, expert check of the polish edits

It cannot charge twice, but **the new program hides other errors**. One must-fix; all other NEW passages are correct for PostgreSQL 18.7 and psycopg 3.

## Error
**Section 7, the retry program**: `except psycopg.OperationalError:  # the connection is gone`, and "The cut arrives as an error, OperationalError."
In psycopg 3 this class also covers a wrong password, a missing database, statement and lock timeouts, deadlocks and a full disk. With a wrong database name the program printed "no answer" five times and ended with exit code 0, nothing charged and the cause never shown.
Right wording:
```python
    except psycopg.OperationalError as error:   # often: connection gone
        print("attempt", attempt, "failed, so try again:", error)
        time.sleep(attempt)
else:
    raise SystemExit("not confirmed after 5 attempts")
```
(`else` belongs to the `for`: it runs only without `break`.) Record the output again. In the text add: "OperationalError also covers other failures, such as a wrong password, so the program prints it."

## Checked by running
- My own relay cut the connection at every point where it mattered (6 in each direction, the COMMIT and its answer included): always 58 and one charge.
- A balance too low and a missing table are not caught: the program stops with the real error. Right.
- `conn.close()` gives 90, leaving the `with` block 58 (round 3). Right.
- `ORDER BY %s` runs and does not sort by the column. Right.
- Foreign key, late total, 830, savepoint: right.

## A cut that is missed
"(It needs the table charges, and the database's address as its argument.)" is gone, and nothing else explains `sys.argv[1]`. Put it back under the first program. The other cuts lose nothing the page needs.
