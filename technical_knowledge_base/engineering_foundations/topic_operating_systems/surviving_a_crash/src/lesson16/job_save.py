import os, torch

def flush_folder(path):
    folder = os.open(path, os.O_RDONLY)
    os.fsync(folder)
    os.close(folder)

def save(state, folder, step):
    name = f'step_{step:06d}.pt'
    if any(old > name for old in good_names(folder)):
        raise RuntimeError(f'{folder} already has later steps')
    path = f'{folder}/{name}'
    with open(path + '.tmp', 'wb') as f:
        torch.save(state, f)
        f.flush()
        os.fsync(f.fileno())
    os.rename(path + '.tmp', path)
    flush_folder(folder)
    # only now: delete all but the last two
    for old in good_names(folder)[:-2]:
        os.remove(f'{folder}/{old}')

def good_names(folder):
    return sorted(n for n in os.listdir(folder) if n.endswith('.pt'))

def load_newest(folder):
    broken = []
    for name in reversed(good_names(folder)):
        try:
            state = torch.load(f'{folder}/{name}')
        except Exception as error:
            print('cannot read', name, '-', str(error)[:64])
            broken.append(f'{folder}/{name}')
            continue
        for bad in broken:      # an older one loads: set these aside
            os.rename(bad, bad + '.broken')
        return name, state
    return None, None
