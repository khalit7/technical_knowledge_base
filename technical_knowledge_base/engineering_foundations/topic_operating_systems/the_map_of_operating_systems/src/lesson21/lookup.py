"""The Look up tab: the symptom tables of all lessons (lookup_rows.json, written by collect.py) in eight groups; rows that name the same symptom are merged here by hand. Every row of every lesson must be used exactly once."""
import json, os
H = os.path.dirname(os.path.realpath(__file__)); D = json.load(open(H + '/lookup_rows.json'))
c = lambda s: f'<code>{s}</code>'
M = {   # merged or reworded: (rows it stands for), what you see, likely cause, what decides
 'm1': (('2.1', '10.0', '18.0'), '"Killed", exit code 137, no traceback', f'the signal KILL. {c("oom")} and {c("oom_kill")} above 0: the job\'s own memory limit. Only {c("oom_kill")}: the machine or an outer group was full. Both 0: somebody sent it, for example because a stop took too long, or {c("timeout")}', f'{c("memory.events")}, also of the groups above; {c("OOMKilled")} in {c("docker inspect")}'),
 'm2': (('4.4', '20.6'), f'still there after {c("kill -9")}', 'state Z: it has ended, and its parent has not asked. State D: it waits for a disk, a network folder or a card (an <code>fsync</code> ends when it has finished)', f'{c("ps -o stat,wchan:30 -p PID")}; Z: look at the parent; D: the kernel\'s log'),
 'm3': (('3.5', '14.3'), 'Too many open files', 'files, or tensors from workers, that are kept; or a server that really has that many connections (1,024 is a usual limit)', f'the count in {c("/proc/PID/fd")}, twice; {c("ulimit -n")}'),
 'm4': (('3.6', '15.3', '18.6'), '"No space left on device", with room on the disk', f'three causes: shared memory for {c("/torch_...")} is full (Docker\'s 64 MB); no inodes left because of very many small files; a tmpfs is full', f'{c("df -h /dev/shm")}; {c("df -i")}; {c("df -h")} on the folder itself'),
 'm5': (('1.3', '13.0'), 'stands still: hardly any CPU time, no error', 'it waits (state S or D): a deadlock, or the thread that should wake the others is gone', 'state and CPU time, twice; then the stacks of all threads and all workers, with <code>py-spy</code>'),
 'm6': (('7.0', '18.2'), 'slow in the container, fast outside', 'the CPU limit stops the job: a budget that is too small for the work, or threads for the whole machine under a small limit', f'{c("nr_throttled")} in {c("cpu.stat")}, twice; then the number of threads against {c("cpu.max")}'),
 'm7': (('11.4', '20.4'), 'CUDA out of memory, perhaps although your program is small', 'a neighbour has the memory; or much is "reserved but unallocated": holes in PyTorch\'s segments. (If the program is not small: allocated is near the size of the card, the job is too large; Practice, case 2)', f'{c("nvidia-smi")} lists the processes on the card; {c("memory_allocated()")} against {c("memory_reserved()")}'),
 'm8': (('14.4', '18.3'), '"Operation not permitted"', 'a missing capability (a piece of root\'s rights), or the list of allowed calls; io_uring in a container is a usual case', 'does it run in a container? The documentation of this call; Docker\'s list'),
 'm9': (('17.2', '18.4'), '"Permission denied"', 'owner and rights of the file; files that a job in a container wrote belong to user 0', f'{c("ls -l")}; start the job with {c("--user")}'),
 'm10': (('3.7', '9.4'), '"Bus error", exit code 135; or "DataLoader worker ... is killed by signal: Bus error"', f'{c("/dev/shm")} is too small (a DataLoader worker with PyTorch up to 2.9, or shared memory of your own); or somebody shortened a mapped file', f'{c("df -h /dev/shm")}, the PyTorch version; {c("ls -l")}: the size of the mapped file'),
 'm11': (('8.1', '8.2', '8.3'), 'a segmentation fault, and in the kernel\'s log <code>error</code> with a number', 'with an address at or near 0: 4 or 6 is a pointer that was never set, 14 a function that was never set. 7, and sometimes 6 elsewhere: a write to fixed data', 'the address in the same line, and the file named after <code>in</code>'),
 'w1': (('10.2',), '"DataLoader worker exited unexpectedly", or "... is killed by signal: Killed"', 'often a worker that was killed for memory; TERM or a crash can give the same line', D['10.2'][2]),
 'w2': (('10.1',), f'{c("MemoryError")}, or "Unable to allocate ..." with a line number', f'one absurd request, or a limit on addresses ({c("ulimit -v")})', D['10.1'][2]),
 'm12': (('17.4',), D['17.4'][0], D['17.4'][1], f'start with {c("--add-host host.docker.internal:host-gateway")} and connect to that name (the server must listen on more than {c("localhost")}); or {c("--network host")}'),
 'm14': (('4.1',), 'the stop takes 10 s, then 137, although the handler\'s message is in the log', D['4.1'][1], D['4.1'][2]),
 'm13': (('19.3',), D['19.3'][0], D['19.3'][1], 'NVIDIA\'s rule, in lesson 19 at the end of section 6')}
G = [('It died', 'm1 2.0 w1 w2 4.0 m14 4.2 4.3 18.8 2.2 8.0 m11 m10 2.4 m2'),
 ('It is slow', 'm6 7.1 7.2 7.3 7.5 7.4 7.6 5.0 5.1 5.2 5.3 5.4 5.5 12.2 12.3 1.1 1.4 15.0 15.1 15.4 16.4 9.2 9.3 8.4 11.3 10.6 14.0 14.1 19.0 19.1 19.2'),
 ('It stands still', 'm5 13.1 13.2 13.3 13.4 3.0 3.1 14.2'),
 ('Memory looks wrong', '9.1 9.0 10.3 10.4 10.5 11.0 11.1 11.2'),
 ('A result, a log or a file is wrong', '12.0 12.1 12.4 13.5 3.4 3.3 3.2 1.2 2.5 2.6 16.0 16.1 16.2 16.3 16.5 17.1'),
 ('It stops with a message', '1.0 m3 m4 full 15.2 18.1 m8 m9 18.5 18.7 15.5'),
 ('Containers', '2.3 17.0 17.3 m12 17.5 17.6'),
 ('The GPU', '20.0 20.1 20.2 20.3 m7 20.5 m13')]
NEW = {'full': ((15,), '"No space left on device", and <code>df -h</code> shows 100%', 'the disk is full', f'{c("df -h")} on that folder; then {c("du")}, {c("lsof +L1")}')}   # rows that no lesson's table has: (lessons, cells)
used = [k for _, ks in G for x in ks.split() if x not in NEW for k in (M[x][0] if x in M else (x,))]
assert sorted(used) == sorted(D), (set(D) - set(used), [k for k in used if used.count(k) > 1])
# what a pasted message contains: if one of these phrases stands in the typed text, the row is shown
WORDS = {'m1': 'oomkilled|killed process|memory cgroup out of memory|exit code 137', 'w1': 'exited unexpectedly|killed by signal: killed', '4.3': 'killed by signal: terminated', 'm10': 'bus error', 'w2': 'for an array with shape|unable to allocate|std::bad_alloc|can\'t allocate memory|cannot allocate memory',
 'm4': 'no space left on device|shared memory(shm)|errno 28', 'full': 'no space left on device|errno 28|enforce fail at inline_container', 'm3': 'too many open files|errno 24', '18.1': 'resource temporarily unavailable|can\'t start new thread|blockingioerror|errno 11]|thread creation failed', '8.0': 'segmentation fault|segfault|exit code 139', '16.0': 'central directory|pytorchstreamreader',
 '2.3': 'zombie|defunct', 'm5': 'hangs|stuck|frozen|hang', '10.6': 'swap|thrashing', '11.1': 'memory leak', '2.2': 'command not found', 'm7': 'cuda out of memory', 'm8': 'operation not permitted|errno 1]', 'm9': 'permission denied|errno 13',
 '1.0': 'filenotfounderror|no such file or directory|errno 2]|errno 9]|errno 32]|errno 98]', '2.4': 'eoferror|connectionreseterror|exited unexpectedly', '15.5': 'invalid argument|errno 22', '16.1': 'iostream error|enforce fail at inline_container', '16.5': 'input/output error|errno 5]', '17.3': 'connection refused|errno 111', 'm12': 'connection refused|errno 111',
 '18.5': 'read-only file system|errno 30', '18.7': 'failure in name resolution', '20.0': 'driver version is insufficient|found no nvidia driver', '20.1': 'no kernel image is available', '20.2': 'no cuda-capable device', '20.3': 'api mismatch|version mismatch'}
def tr(x):
    if x in NEW: L, cells = NEW[x][0], NEW[x][1:]
    else: keys, cells = (M[x][0], M[x][1:]) if x in M else ((x,), D[x]); L = sorted({int(k.split('.')[0]) for k in keys})
    return (f'<tr data-w="{WORDS[x]}">' if x in WORDS else '<tr>') + ''.join(f'<td>{y}</td>' for y in cells) + '<td>' + ', '.join(f'[[{n}|{n}]]' for n in L) + '</td></tr>'
V = {'lookup': '\n'.join(f'<section class="mo-grp"><h3>{t}</h3>\n<div class="tw"><table class="mo-t mo-lk"><thead><tr><th>you see</th><th>likely cause</th><th>what decides</th><th>lesson</th></tr></thead><tbody>\n' + '\n'.join(tr(x) for x in ks.split()) + '\n</tbody></table></div></section>' for t, ks in G), 'lookup n': sum(len(ks.split()) for _, ks in G), 'lookup raw': len(D)}
assert set(WORDS) <= {x for _, ks in G for x in ks.split()}
