"""The Practice tab's drill and decision tree. Both come from the former Debug lab of the topic root (27 cases, October 2026: cases/old_drill.json, cases/old_tree.json); wording new, answers led to the lessons."""
import html
# what is seen, the line on the screen ('' if none), the right first look, three others, why, lesson (or the case below)
DRILL = [
 ('A worker cannot hand over its batch.', 'unable to allocate shared memory(shm) for file </torch_...>: No space left on device', 'df -h /dev/shm', ['nvidia-smi', 'ulimit -n', 'free -m'], 'The message names shared memory: look at the size of <code>/dev/shm</code>.', '[[3]]'),
 ('Memory use climbs during the first epoch, but the RSS of each worker looks steady.', '', 'grep Private /proc/PID/smaps_rollup, for a worker', ['top, column RES', 'nvidia-smi', 'df -h'], 'RSS counts shared pages in full in every process, so it hides the copying. Only the private part shows it.', '[[9]]'),
 ('The log simply stops.', 'exit code 137', 'grep oom /sys/fs/cgroup/memory.events', ['py-spy dump', 'df -h /dev/shm', 'ulimit -n'], '137 is KILL. The counters say whether the kernel sent it for memory.', '[[10]]'),
 ('Training ends with an error about a worker, which has no traceback of its own.', 'DataLoader worker (pid(s) 14) exited unexpectedly', 'grep oom /sys/fs/cgroup/memory.events', ['strace on the trainer', 'nvidia-smi', 'df -h'], 'A worker that goes without a word was usually ended by a signal; memory is a common reason. If both counters are 0, was somebody stopping the job? Then read further up in the log.', '[[10]]'),
 ('One process of the job has vanished, and it was not the one that was growing.', '', 'the kernel\'s log, and /proc/PID/oom_score of those still there', ['top, sorted by CPU', 'ulimit -a', 'df -h'], 'The OOM killer takes the process with the most points, not the one that asked last.', '[[10]]'),
 ('A traceback about memory, and the process could still print it.', 'Unable to allocate 1.00 TiB for an array', 'the size in the message', ['memory.events', 'nvidia-smi', 'py-spy dump'], 'A traceback means that a request was refused, not that somebody was killed. Is the size absurd?', '<a href="#pr-memerr">case 1</a>'),
 ('Out of memory on the card.', 'CUDA out of memory. Tried to allocate ...', 'reserved against allocated memory (torch.cuda.memory_summary())', ['free -m', 'memory.events', 'ulimit -v'], 'The card\'s memory is managed by PyTorch and the driver, not by the kernel\'s OOM killer.', '<a href="#pr-cuda">case 2</a>'),
 ('A calculation over 700 MiB of data in a container with 512 MiB of memory and some swap (1 MiB is 1,048,576 bytes). It takes many times longer than one over 300 MiB, the CPUs are mostly idle, nothing crashes.', '700 MiB working set, pass 1:  11.66 s, major faults 23674, swap in use 255 MiB', 'vmstat 1, columns si and so', ['nvidia-smi', 'ulimit -n', 'df -h /dev/shm'], 'The data are larger than the memory: pages go to swap and come back, and each return is a major fault, a wait for the disk.', '[[10]]'),
 ('The same program with the same two threads runs in a new container. A step used to take 63 ms.', 'step time: median 292 ms', 'nr_throttled in cpu.stat, twice', ['free -m', 'df -h', 'ulimit -n'], 'Slow in a container: is the group being stopped by its budget?', '<a href="#pr-throttle">case 3</a>'),
 ('Steps are slow in a container that was started with a small CPU limit. The job prints:', 'os.cpu_count() = 32; torch threads = 16', 'cat cpu.max', ['nvidia-smi', 'df -h', 'memory.events'], 'The number of threads comes from the machine, the CPU time from the budget. Compare the two.', '<a href="#pr-threads">case 4</a>'),
 ('The loop has a clock of its own, and it prints:', 'num_workers=0: 32 ms per step; waiting for data 94%', 'py-spy dump on the trainer', ['df -h /dev/shm', 'memory.events', 'ulimit -n'], 'In which line does the main thread spend its time: in the model or in the data?', '<a href="#pr-starve">case 5</a>'),
 ('A new worker cannot be started.', 'BlockingIOError: [Errno 11] Resource temporarily unavailable', 'pids.max and pids.events', ['free -m', 'df -h', 'nvidia-smi'], 'When starting a process fails with this error in a container, it is usually the limit on processes and threads.', '<a href="#pr-pids">case 6</a>'),
 ('<code>ps</code> in the container lists processes that never go away.', '  PID  PPID STAT COMMAND\n    8     1 Z    sleep', 'who is number 1, and does it ask for exit codes?', ['free -m', 'cpu.stat', 'df -h'], 'State Z with parent 1: they have ended, and number 1 does not ask for the exit codes.', '[[2]]'),
 ('The trainer was killed, and for some seconds its workers are still there.', '  PID  PPID STAT CMD\n 3133     1 Sl   python /job/train.py', 'are they orphans? (their parent\'s number is 1)', ['df -h', 'ulimit -n', 'cpu.stat'], 'Parent 1 with the job\'s own command line: orphans. (On a desktop the new parent can be a <code>systemd</code> with another number.)', '[[2]]'),
 ('Every stop takes the full ten seconds.', 'exit code 137', 'does the program at number 1 have a handler for TERM?', ['free -m', 'df -h', 'cpu.stat'], 'Ten seconds are Docker\'s grace period. TERM had no effect.', '[[4]]'),
 ('The stop was immediate, but the last checkpoint is old.', 'exit code 143', 'is there a handler for TERM in the code?', ['memory.events', 'df -h', 'ulimit -n'], '143 = 128 + 15: TERM did what it does without a handler.', '[[4]]'),
 ('The job was stopped. Did it stop well?', 'got signal 15; will checkpoint and exit', 'the lines after it in the log, and the time of the checkpoint', ['nvidia-smi', 'ulimit -n', 'df -h'], 'This is the good case. Make sure that the save was finished before the grace period was over.', '[[4]]'),
 ('The job has a handler for TERM, and still the stop takes ten seconds and saves nothing. The handler\'s message is not in the log.', 'exit code 137', 'who is number 1? (ps -o pid,ppid,args)', ['memory.events', 'df -h', 'nvidia-smi'], 'If number 1 is a shell, the signal ends there. <code>exec</code> before the command cures it.', '[[4]]'),
 ('Somebody sent TERM to "the job" with <code>pkill -f</code>, and instead of a checkpoint there is an error.', 'DataLoader worker (pid(s) 18) exited unexpectedly', 'which processes got the signal?', ['df -h', 'memory.events', 'cpu.stat'], 'The workers have the same command line, so they were hit too, and first.', '[[4]]'),
 ('A new worker never delivers anything: no error, no CPU time.', '', 'its state and WCHAN, then py-spy on the worker', ['df -h', 'free -m', 'cpu.stat'], 'Asleep in a futex wait right after <code>fork</code>: a lock that was taken at that moment.', '[[13]]'),
 ('After a while a file cannot be opened.', '[Errno 24] Too many open files: \'/work/samples/124.bin\'', 'ls /proc/PID/fd | wc -l, twice, and the limit', ['free -m', 'cpu.stat', 'nvidia-smi'], 'Count them. If the number grows, it is a leak.', '[[3]]'),
 ('The loop keeps its batches in a list.', 'Too many open files. Communication with the workers is no longer possible', 'what the numbers in /proc/PID/fd lead to', ['df -h', 'memory.events', 'py-spy dump'], 'Hundreds of deleted <code>/dev/shm/torch_...</code>: each tensor from a worker holds one.', '[[3]]'),
 ('The last checkpoint does not load, and nobody killed the job.', 'failed finding central directory', 'df -h on the folder with the checkpoints', ['nvidia-smi', 'cpu.stat', 'ulimit -n'], 'The end is missing. If nobody interrupted the save, the disk was probably full.', '[[16]]'),
 ('Everything was saved. After a power cut the file is empty.', '', 'does the program call fsync before rename?', ['nvidia-smi', 'ulimit -n', 'cpu.stat'], '<code>write</code> had only reached the page cache.', '[[16]]'),
 ('The first epoch is much slower than all the others.', '', 'read_bytes in /proc/PID/io, in both epochs', ['nvidia-smi', 'ulimit -n', 'pids.events'], 'The first one reads from the disk, the later ones from the page cache.', '[[15]]'),
 ('Steps are slow, the CPUs are idle, the workers are in state D.', '', 'WCHAN of the workers, and what the disk delivers', ['cpu.stat', 'ulimit -n', 'torch.cuda.memory_summary()'], 'D with idle CPUs: they wait for a disk or a network folder. (If <code>vmstat 1</code> shows <code>si</code> and <code>so</code>, it is swap: [[10]].)', '[[15]]'),
 ('<code>top</code> shows much time in <code>sy</code> for the workers.', '', 'sudo strace -f -c on one worker, for a few seconds', ['nvidia-smi', 'memory.events', 'df -h /dev/shm'], 'Time in the kernel is time in system calls: which one, and how many? Often millions of tiny reads.', '[[1]]')]
assert len(DRILL) == 27
PLACE = [2, 0, 3, 1, 1, 3, 0, 2, 0, 1, 3, 3, 2, 0, 1, 2, 3, 0, 2, 1, 0, 3, 1, 1, 2, 0, 3]   # where the right answer stands: a fixed list without a pattern
assert len(PLACE) == 27
def card(i, d):
    seen, shown, good, bad, why, where = d; o = bad[:]; o.insert(PLACE[i], good)
    return f'<details class="mo-qa"><summary>{i + 1}. {seen}</summary>' + (f'<pre class="mo-code">{html.escape(shown, quote=False)}</pre>' if shown else '') + '<p>What do you look at first? ' + '; '.join(f'<b>{"abcd"[k]}</b> {html.escape(x, quote=False)}' for k, x in enumerate(o)) + f'</p><details class="mo-why"><summary>Answer</summary><p><b>{"abcd"[o.index(good)]}</b>: {html.escape(good, quote=False)}. {why} ({where})</p></details></details>'
V = {'drill': '\n'.join(card(i, d) for i, d in enumerate(DRILL))}
# the tree: a branch is (label, question, [children]), an end is (label, text). walk_tree.py walks it with every case.
c = lambda x: f'<code>{x}</code>'
TREE = [
 ('It is gone', 'Question 5: how did it end?', [
  ('"Killed" or 137, no traceback', 'Was somebody stopping it at that moment?', [
   ('Yes', 'It did not end in time. Is the handler\'s message in the log? Yes: the rest of the step and the saving took longer than the grace period. No: number 1 has no handler, or it is a shell that keeps the signal. [[4]].'),
   ('No, it was at work', 'Read ' + c('memory.events') + ' (or <code>OOMKilled</code> in <code>docker inspect</code>).', [
    ('oom and oom_kill above 0', 'The job\'s own limit. Now question 3: whose memory grows? ([[10]]) If it is the private part of forked workers: [[9]].'),
    ('only oom_kill above 0', 'The machine or an outer group was full. [[10]].'),
    ('both 0', 'Somebody sent KILL: a person, a ' + c('timeout') + ', whatever manages the job ([[4]]). Which file was being written? Look at its length ([[16]]).')])]),
  ('143', 'TERM, and no handler for it. [[4]].'),
  ('0, after a stop', 'The good case. Look in the log whether the save was finished. [[4]].'),
  ('139 or 135', '139: a wrong address ([[8]]). 135: a mapped file that was shortened, or shared memory that was full ([[9]], [[3]]).'),
  ('134', 'A C library gave up and ended the program itself; its message stands just above. (128 + 6, the rule of [[4]].)'),
  ('124, 126 or 127', '124: ' + c('timeout') + ' ended it ([[18]]). 126: the file may not be run. 127: the shell found no such program ([[2]]).'),
  ('Only one process of the job has vanished', 'The kernel\'s log says whom the OOM killer took and why. [[10]].'),
  ('1, with a message', 'Question 4: what does the message name?', [
   ('A DataLoader worker', 'Question 5 for that worker. If the message names a signal: "Killed": ' + c('memory.events') + ' ([[10]]); "Terminated": the stop hit the workers too ([[4]]); "Bus error": ' + c('/dev/shm') + ' ([[3]]); "Segmentation fault": [[8]]. If it says only "exited unexpectedly", any of these is possible: ' + c('memory.events') + ' first ([[10]]); if both counters are 0, was somebody stopping the job ([[4]])? Before the first batch: read further up in the log, and look for the line ' + c('if __name__ == "__main__":') + ' ([[2]]).'),
   ('Shared memory, "No space left on device"', c('df -h /dev/shm') + ' ([[3]]). On another path: ' + c('df -h') + ' and ' + c('df -i') + ' ([[15]]).'),
   ('Too many open files', 'Count ' + c('/proc/PID/fd') + ', twice, and see what the entries lead to. [[3]].'),
   ('MemoryError, "Unable to allocate"', 'A refused request. <a href="#pr-memerr">Case 1</a> below.'),
   ('CUDA out of memory', '<a href="#pr-cuda">Case 2</a> below, and [[11]].'),
   ('Resource temporarily unavailable, "can\'t start new thread"', 'The limit on processes and threads. <a href="#pr-pids">Case 6</a> below.'),
   ('An odd error while saving, or a checkpoint that does not load', 'The length of the file, the room on the disk (' + c('df -h') + '), then the order of saving. [[16]].'),
   ('Something else', 'Paste the message into {{Look up|#t-look}}: GPU driver, rights, network and more stand there.')])]),
 ('It is slow', 'Question 1: in which state are the trainer\'s threads?', [
  ('State R', 'Question 2: does ' + c('nr_throttled') + ' grow?', [
   ('Yes', 'The CPU limit stops the job: too many threads or too small a budget. [[7]]; <a href="#pr-throttle">cases 3</a> and <a href="#pr-threads">4</a> below.'),
   ('No, but the time in the queue grows', 'Too many threads want the same CPUs: somebody else\'s, or your own, if the job is pinned to a few (' + c('taskset -acp PID') + '). [[5]].'),
   ('Neither', 'It is a lot of work. Which? ' + c('py-spy') + ' stands in the lines that prepare the data: <a href="#pr-starve">case 5</a> below. Much ' + c('sy') + ' in ' + c('top') + ': system calls ([[1]]). In a virtual machine, ' + c('st') + ' in ' + c('top') + ' ([[19]]).')]),
  ('The trainer sleeps, the workers are in state R', 'Does ' + c('nr_throttled') + ' grow? Yes: the workers are being stopped by the CPU limit ([[7]]). No: the trainer waits for data that are being prepared (<a href="#pr-starve">case 5</a> below; [[7]]).'),
  ('State D, the CPUs mostly idle', c('vmstat 1') + ': do ' + c('si') + ' and ' + c('so') + ' stay above 0? Yes: thrashing ([[10]]). No: they wait for the disk or a network folder ([[15]]).'),
  ('Only the first epoch is slow', 'The page cache was empty. [[15]].')]),
 ('It stands still', 'Question 1 says: asleep. Question 4: which process, and where?', [
  ('A new worker, asleep in a futex wait', c('fork') + ' while another thread held a lock. [[13]].'),
  ('Several threads, each asleep at a lock', 'A deadlock: print all stacks and look for the circle. [[13]].'),
  ('The trainer sleeps in get', 'Is the producer still there? [[13]].'),
  ('Somebody reads from a pipe', 'Who still holds the writing end? [[3]].'),
  ('Somebody writes into a pipe', 'It is full, and nobody reads it. [[3]].'),
  ('State D', 'A disk, a network folder or a card that does not answer. [[15]]; [[20]].'),
  ('Not asleep: one CPU at 100%', 'A wait that asks again and again. [[13]].'),
  ('The container does not react to a stop', 'Who is number 1? [[4]].')]),
 ('It gets bigger', 'Question 3: whose memory?', [
  ('The private part of each worker, and it levels off', 'Copies after ' + c('fork') + ', made by reading Python objects. [[9]].'),
  ('It grows with every step, without end', 'A leak: something is kept. Two snapshots of ' + c('tracemalloc') + '. [[10]], [[11]].'),
  ('It stays high after the work', 'Freed is not given back. [[11]].'),
  ('The container is nearly full, the processes are small', 'Files in ' + c('/dev/shm') + ' count too: ' + c('shmem') + ' in ' + c('memory.stat') + '. [[10]].'),
  ('Only VmSize', 'Promises, harmless. [[9]].'),
  ('Only free shows it', 'File copies in the page cache; look at "available". [[10]].')]),
 ('Something is left behind, or missing', 'What?', [
  ('Processes in state Z', 'Their parent has not asked for the exit code. [[2]].'),
  ('Workers without a trainer', 'Orphans. [[2]].'),
  ('A disk that stays full after a delete', 'A process still has the file open: ' + c('lsof +L1') + '. [[15]].'),
  ('A file that is empty or broken after a kill or a power cut', 'Question 4: how is it written? In place, or beside with ' + c('fsync') + ' and ' + c('rename') + '? [[16]].')])]
def draw(n):
    if len(n) == 2: return f'<details><summary>{n[0]}</summary><p>{n[1]}</p></details>'
    return f'<details><summary>{n[0]}</summary><p class="q">{n[1]}</p>' + ''.join(map(draw, n[2])) + '</details>'
V['tree'] = ''.join(map(draw, TREE))
