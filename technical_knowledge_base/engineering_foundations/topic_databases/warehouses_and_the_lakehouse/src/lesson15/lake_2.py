import pyarrow.parquet as pq

def on_disk():  # the message ids in each data file in the folder
    return sorted(pq.read_table(f)['id'].to_pylist()
                  for f in folder.rglob('*.parquet'))

# Step 2: the next append. In a real table it is
# tonight's; this one has no rows.
table.append(messages.slice(0, 0))

snapshots = [s.snapshot_id for s in table.snapshots()]
old = table.scan(snapshot_id=snapshots[3]).to_arrow()  # list 4
print('as of list 4:', sorted(old['id'].to_pylist()))
print('on the disk:', on_disk())

# Step 3: expire all snapshots but the last.
table.maintenance.expire_snapshots().by_ids(snapshots[:-1]).commit()
print('snapshots left:', len(table.snapshots()))
print('on the disk:', on_disk())

# What the last snapshot needs: the top file, its short list,
# its parts, and the data files on them.
last = table.current_snapshot()
keep = {table.metadata_location, last.manifest_list}
keep |= {part.manifest_path for part in last.manifests(table.io)}
keep |= {task.file.file_path for task in table.scan().plan_files()}

# Steps 4 and 5: delete all other files, data files and
# list files, in one loop.
# Only while nobody reads or writes the table!
for file in (folder / 'chat').rglob('*.*'):
    if f'file://{file}' not in keep:
        file.unlink()
print('on the disk:', on_disk())
lists = [f for f in (folder / 'chat').rglob('*.*')
         if f.suffix != '.parquet']
print('files of the list:', len(lists))
