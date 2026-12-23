import pyarrow.parquet as pq

def ids(paths):          # the message ids in each of these files
    return sorted(pq.read_table(p)['id'].to_pylist() for p in paths)
def listed(some_table):  # plan_files(): the files that a scan would open
    return ids(task.file.file_path for task in some_table.scan().plan_files())

print('list 4:', listed(reader))
print('list 5:', listed(catalog.load_table('chat.messages')))
print('the pointer:', Path(table.metadata_location).name)
