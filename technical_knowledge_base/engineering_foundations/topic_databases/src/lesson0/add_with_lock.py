import fcntl, sys
from add_message import add_message


def add_message_locked(path, *message):
    with open(path + ".lock", "w") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)    # wait until it is free
        add_message(path, *message)         # read, change, write


if __name__ == "__main__":
    add_message_locked(*sys.argv[1:])
