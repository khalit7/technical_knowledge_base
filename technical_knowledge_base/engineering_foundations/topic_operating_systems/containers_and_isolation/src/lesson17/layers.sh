# layers.sh: needs root, in a virtual machine
mkdir debian torch change work all
echo 'print("training")' > debian/train.py
echo 'about Debian'      > debian/readme.txt
echo 'about PyTorch'     > torch/notes.txt
mount -t overlay overlay -o lowerdir=torch:debian,upperdir=change,workdir=work all
