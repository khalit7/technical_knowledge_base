import ctypes, os, time

number = ctypes.c_int(11)             # a whole number: 4 bytes
address = ctypes.addressof(number)    # where it is

if os.fork() == 0:                    # the new process: the evaluator
    number.value = 22
    print('evaluator', hex(address), number.value, flush=True)
    time.sleep(2)                     # stay alive meanwhile
else:                                 # the first process: the trainer
    time.sleep(1)                     # let the evaluator write first
    print('trainer  ', hex(address), number.value, flush=True)
    os.wait()
