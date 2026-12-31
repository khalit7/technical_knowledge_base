"""Lesson 16: writes a new checkpoint over an old one in one of three ways and prints after every step where it is, so that the power can be cut there. See s16_power_cut.sh."""
import os, sys, time

way, folder = sys.argv[1], sys.argv[2]
OLD, NEW = b'old!' * 250_000, b'NEW!' * 250_000          # 1,000,000 bytes each
path = folder + '/ckpt'
WAIT = float(os.environ.get('WAIT', 0.2))                # seconds between a step and its message, at which the power goes
say = lambda s: (time.sleep(WAIT), print('STEP', s, flush=True), print('CUT', s[0], flush=True), time.sleep(0.5))
if way == 'check':
    names = sorted(n for n in os.listdir(folder) if n != 'lost+found'); c = open(path, 'rb').read()
    print('AFTER', {OLD: 'the old one, complete', NEW: 'the new one, complete'}.get(c, f'BROKEN: {len(c):,} bytes, {c.count(b"NEW!") * 4:,} of them new'), names); sys.exit()
with open(path, 'wb') as f: f.write(OLD); f.flush(); os.fsync(f.fileno())
os.sync(); say('0 the old checkpoint is safe')
if way == 'in-place':                                    # WRONG: the old one is destroyed before the new one is complete
    f = open(path, 'wb'); say('1 opened: the file is cut to 0 bytes')
    f.write(NEW[:500_000]); f.flush(); say('2 half is written')
    f.write(NEW[500_000:]); f.flush(); say('3 all is written')
    os.fsync(f.fileno()); say('4 fsync')
else:                                                    # beside; 'no-fsync' leaves out the one step that matters
    f = open(path + '.tmp', 'wb'); say('1 ckpt.tmp created')
    f.write(NEW[:500_000]); f.flush(); say('2 half is written')
    f.write(NEW[500_000:]); f.flush(); say('3 all is written')
    if way == 'beside': os.fsync(f.fileno()); say('4 fsync of the file')
    os.rename(path + '.tmp', path); say('5 renamed')
    d = os.open(folder, os.O_RDONLY); os.fsync(d); say('6 fsync of the folder')
