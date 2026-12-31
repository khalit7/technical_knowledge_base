# lesson 15, sections 1 and 2: a name, an inode, blocks; two names; a link by path. In a container.
cd /tmp; head -c 20000 /dev/zero > ckpt
run() { echo "\$ $1"; eval "$1"; }
run "stat -c '%n: %s bytes, %b pieces of %B bytes, %h name' ckpt"
run "ln ckpt best"; run "ls -i ckpt best"; run "stat -c '%n: %h names' ckpt best"; run "rm ckpt"; run "stat -c '%n: %s bytes, %h name' best"
echo "=== soft"; run "ln -s best latest"; run "ls -i best latest"; run "cat latest | wc -c"; run "rm best"; run "cat latest"; :
echo "=== hole"; python3 -c "f = open('hole', 'wb'); f.seek(999999); f.write(b'x')"; run "stat -c '%s bytes, %b pieces of %B bytes' hole"
