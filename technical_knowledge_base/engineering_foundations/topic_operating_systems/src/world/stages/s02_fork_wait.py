"""Lesson 2: fork, exec and wait, seen from both sides.
RUN: box -- python3 s02_fork_wait.py"""
import os

print(f'trainer: I am process {os.getpid()}', flush=True)
child = os.fork()                                        # from here on there are two of us
if child == 0:
    print(f'worker 0: fork gave me 0; I am process {os.getpid()}, my parent is {os.getppid()}', flush=True)
    os.execvp('sh', ['sh', '-c', 'echo "worker 0: now I am another program, still process $$"; exit 3'])
print(f'trainer: fork gave me {child}, the number of my child', flush=True)
who, status = os.wait()                                  # sleeps until a child has ended
print(f'trainer: process {who} ended with exit code {os.waitstatus_to_exitcode(status)}')
