# how many system calls the three layouts need, in a container: strace -c counts; an empty run is taken off
cd /tmp; cp /work/*.py .; python3 make_data.py data.bin; sed -i "s#/sys/block/vdb/stat#/proc/self/stat2#" files.py; python3 - <<'P'
s = open('files.py').read(); a = s.index('def disk'); b = s.index('def paths'); open('files.py', 'w').write(s[:a] + 'def disk(): return 0, 0\n' + s[b:])
P
python3 files.py make; sed -i 's/    P = paths(sys.argv\[2\])/    P = [] if sys.argv[2] == "nothing" else paths(sys.argv[2])/; ' files.py
for k in nothing one_file ten_shards many_files; do strace -f -c -o c.txt python3 files.py read $k ordered > /dev/null; echo "$k: $(tail -1 c.txt | awk '{print $4}') calls"; done
strace -o t.txt python3 files.py read many_files ordered > /dev/null; grep -A9 'rows/05000' t.txt | sed 's/"[^"]\{40,\}"\.*/"..."/' | head -10
