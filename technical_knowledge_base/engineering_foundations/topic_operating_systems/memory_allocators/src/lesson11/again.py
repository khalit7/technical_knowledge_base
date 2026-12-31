import os, resource, sys

def faults():
    return resource.getrusage(resource.RUSAGE_SELF).ru_minflt

size = int(sys.argv[1])
for n in (1, 2, 3):
    before = faults()
    block = os.urandom(size)                  # take and fill a block
    del block                                 # and free it
    print(f'block {n}: {faults() - before:6,} faults')
