echo '-- docker as it comes'; box -- python3 b5_small_shm.py
echo '-- with --shm-size=1g'; BOXFLAGS=--shm-size=1g; box -- python3 b5_small_shm.py; true
