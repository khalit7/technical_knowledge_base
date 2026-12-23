Can it be published: no, not with the nightly export as printed; yes, once the correction below is in. Nothing else is wrong.

## Error: the nightly export can replace a good day with an empty file

If psql fails, the shell still runs the Python part. I ran the printed block with the server stopped: day.csv was empty, DuckDB wrote a Parquet file with 0 rows over the good one (27,221 rows), and the block ended with exit code 0, so no job scheduler would notice. USE_TMP_FILE does not help: the file is complete, but empty.

OLD (code):
```
  TO STDOUT (FORMAT csv, HEADER)" > day.csv

# a short Python program, up to the line END
```
NEW (code):
```
  TO STDOUT (FORMAT csv, HEADER)" > day.csv &&

# only if psql succeeded (&&): a short Python program, up to the line END
```
Tested: with the server up it gives the same file (27,221 rows, 435,774 bytes); with the server stopped the old file stays and the block ends with an error.

OLD (text): "so nobody reads half a file."
NEW (text): "so nobody reads half a file. And the <code>&amp;&amp;</code> stops the job if psql failed; without it, an empty file would replace a good one."
