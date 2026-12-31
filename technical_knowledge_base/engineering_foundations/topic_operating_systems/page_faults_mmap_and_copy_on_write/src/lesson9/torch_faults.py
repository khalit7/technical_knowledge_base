import resource
import torch

use = resource.getrusage(resource.RUSAGE_SELF)
disk = next(int(line.split()[1]) for line in open('/proc/self/io') if line.startswith('read_bytes'))
print(f'{use.ru_minflt:,} minor faults, {use.ru_majflt:,} major faults, {disk:,} bytes from the disk')
