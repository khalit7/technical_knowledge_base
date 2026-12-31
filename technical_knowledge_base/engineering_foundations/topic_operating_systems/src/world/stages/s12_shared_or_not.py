"""Lesson 12: a thread shares the memory of its process, a forked process has a copy.
RUN: box -- python3 s12_shared_or_not.py"""
import os, threading

steps = [0]


def add(): steps[0] += 1; print(f'  in process {os.getpid()}, thread {threading.get_native_id()}: steps = {steps[0]}', flush=True)


t = threading.Thread(target=add); t.start(); t.join(); print('after a thread:   the trainer sees', steps[0], flush=True)
if os.fork() == 0: add(); os._exit(0)
os.wait(); print('after a process:  the trainer sees', steps[0])
