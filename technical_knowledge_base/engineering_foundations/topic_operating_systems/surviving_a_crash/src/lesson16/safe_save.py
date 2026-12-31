import os

def save(data, path):
    beside = path + '.tmp'
    # 1. write a new file beside the old one
    with open(beside, 'wb') as f:
        f.write(data)
        # 2. Python's buffer to the kernel
        f.flush()
        # 3. the kernel's copy to the disk
        os.fsync(f.fileno())
    # 4. the good name now leads to the new file
    os.rename(beside, path)
    folder = os.open(os.path.dirname(path) or '.', os.O_RDONLY)
    # 5. the folder's list to the disk
    os.fsync(folder)
    os.close(folder)
