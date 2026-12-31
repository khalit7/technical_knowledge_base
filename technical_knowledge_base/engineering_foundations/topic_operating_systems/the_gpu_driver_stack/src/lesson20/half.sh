# In an ordinary container on the PC (no GPU given to it): which floors of the driver can a program find here?
echo '$ head -1 /proc/driver/nvidia/version'
head -1 /proc/driver/nvidia/version | sed 's/  Release Build.*//'
echo '$ ls /dev | grep nvidia | wc -l'
ls /dev | grep nvidia | wc -l
echo '$ python3 -c "import ctypes; ctypes.CDLL('"'libcuda.so.1'"')"'
python3 -c "import ctypes; ctypes.CDLL('libcuda.so.1')" 2>&1 | tail -1
echo '$ dmesg | grep Xid'
dmesg 2>&1 | grep -v '^\[' | head -1
