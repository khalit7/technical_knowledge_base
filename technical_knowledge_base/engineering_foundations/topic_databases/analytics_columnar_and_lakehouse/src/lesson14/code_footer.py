import pyarrow.parquet as pq

with open('messages.parquet', 'rb') as f:
    f.seek(-8, 2)  # 8 bytes back; 2: from the end
    last = f.read()
# four bytes make one number, the smallest part first
print(int.from_bytes(last[:4], 'little'), last[4:])

footer = pq.ParquetFile('messages.parquet').metadata
print(footer.num_row_groups, 'row groups,', footer.num_columns, 'columns')

piece = footer.row_group(40).column(5)  # both count from 0
print(piece.path_in_schema, piece.dictionary_page_offset,
      piece.total_compressed_size)

times = footer.row_group(40).column(6).statistics
print(times.min, 'to', times.max)
