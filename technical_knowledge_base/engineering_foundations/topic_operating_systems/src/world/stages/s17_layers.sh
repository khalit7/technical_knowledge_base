# Lesson 17: three layers seen as one folder (overlayfs). The small machine's example.
# RUN: guest -- 'sh s17_layers.sh'
cd /tmp; mkdir -p debian torch change work all
echo 'print("version 1")' > debian/train.py; echo dash > debian/sh; echo 'about torch' > torch/notes.txt
mount -t overlay overlay -o lowerdir=torch:debian,upperdir=change,workdir=work all
echo "all together: $(ls all | tr '\n' ' ')"
echo 'print("version 2")' > all/train.py; rm all/notes.txt
echo "after changing train.py and removing notes.txt: $(ls all | tr '\n' ' ')"
echo "debian/train.py is still: $(cat debian/train.py);  torch/notes.txt is still: $(cat torch/notes.txt)"
echo 'the layer of changes:'; stat -c '  %n: %F' change/*
