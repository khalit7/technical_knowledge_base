# used by the run scripts: a guest (virtual machine) with one small disk image that stays between two starts; -X cuts the power when the word is printed
G=$HOME/kb_data/os/lab/guest; W=${W:?a work folder outside the repository}
first(){ # disk size, word that cuts the power ("" for none), commands
 rm -f $W/d.img; if [ -n "$2" ]; then $G -d $W -D $W/d.img -S $1 -X "$2" -t 200 -- "$3"; else $G -d $W -D $W/d.img -S $1 -t 200 -- "$3"; fi 2>&1 | tr -d '\r' > $W/a.txt; }
after(){ $G -d $W -D $W/d.img -t 60 -- "$1" 2>&1 | tr -d '\r' | sed -e '0,/^GUEST kernel/d' -e '/^GUEST exit/,$d'; }
MK='mkfs.ext4 -q -b 4096 /dev/vdb; mount /dev/vdb /mnt; cd /mnt'
