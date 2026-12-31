# Lesson 1: what one print asks the kernel for.
# RUN: box -- sh s01_print.sh
echo '-- hello.py:'; echo "print('hello')" | tee /tmp/hello.py
strace -e trace=write python3 /tmp/hello.py
echo '-- the same by hand: os.write (Python), write (C)'
strace -e trace=write python3 -c "import os; os.write(1, b'hello\n')"
gcc -O2 -Wall -o /tmp/hello s01_hello.c && strace /tmp/hello 2>&1 | grep -E 'write|exit|hello'
echo '-- all calls of each program'
strace -o /tmp/a python3 /tmp/hello.py; strace -o /tmp/b /tmp/hello; strace -o /tmp/c python3 -I -S -c pass
echo "Python with one print: $(grep -c '(' /tmp/a) calls, $(grep -c 'write(1' /tmp/a) of them the print"
echo "Python that does nothing: $(grep -c '(' /tmp/c) calls (without its site module)"
echo "C with one write: $(grep -c '(' /tmp/b) calls"
echo '-- 1,000 prints into a file: Python collects them first'
python3 -c "print('for i in range(1000): print(i)')" > /tmp/many.py; strace -e trace=write python3 /tmp/many.py 2>&1 >/tmp/out | grep write | cut -c1-20,60-
echo "bytes in the file: $(wc -c < /tmp/out)"
echo '-- 1,000 prints, each sent at once (python3 -u)'; strace -e trace=write python3 -u /tmp/many.py 2>&1 >/tmp/out | grep -c '^write(1'
