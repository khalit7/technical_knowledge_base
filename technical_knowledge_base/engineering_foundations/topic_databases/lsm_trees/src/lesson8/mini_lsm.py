LIMIT = 3                           # a full memtable: three keys
DELETED = object()                  # the marker of section 7
log, memtable, files = [], {}, []   # the newest file comes first

def put(key, value):
    log.append((key, value))        # first the log
    memtable[key] = value           # then memory
    if len(memtable) == LIMIT:
        flush()

def flush():
    files.insert(0, sorted(memtable.items()))  # sorted by key
    memtable.clear()
    log.clear()                     # all of it is in a file now

def get(key):
    for part in [memtable] + [dict(f) for f in files]:  # newest first
        if key in part:
            return None if part[key] is DELETED else part[key]
    return None                     # every file was asked

def delete(key):
    put(key, DELETED)               # a delete is a write

def compact():                      # all files into one
    newest = {}
    for f in reversed(files):       # oldest first, so newer values win
        newest.update(f)
    live = [(k, v) for k, v in newest.items() if v is not DELETED]
    files[:] = [sorted(live)]
