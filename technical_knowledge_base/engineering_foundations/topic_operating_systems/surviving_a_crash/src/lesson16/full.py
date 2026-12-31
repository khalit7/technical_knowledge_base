import os, threading, torch
# the problem of part 5: a deleted log that is still open grows while torch.save writes over the old checkpoint
from job_save import save
layers = {f'layer {i}': torch.ones(250_000) for i in range(10)}
torch.save(layers, 'ckpt.pt'); print('good checkpoint:', f"{os.path.getsize('ckpt.pt'):,} bytes")
log = open('eval.log', 'wb', buffering=0); os.remove('eval.log'); going = True
def grow():
    while going:
        try: log.write(bytes(500_000))
        except OSError: pass
t = threading.Thread(target=grow); t.start()
while os.statvfs('.').f_bavail * 4096 > 1_000_000: pass
for how in ('by name', 'to a file object'):
    try: torch.save(layers, 'ckpt.pt' if how == 'by name' else open('ckpt.pt', 'wb')); print(how, 'saved')
    except Exception as e: print(f'{how}: {type(e).__name__}: {str(e)[:70]}, {os.path.getsize("ckpt.pt"):,} bytes there')
    try: torch.load('ckpt.pt'); print('  it loads')
    except Exception as e: print('  loading:', str(e)[:90])
going = False; t.join()
os.system('df -B1000000 . | tail -1; du -s -B1000000 .')
print('log emptied'); open(f'/proc/{os.getpid()}/fd/{log.fileno()}', 'wb').close(); os.system('df -B1000000 . | tail -1'); os.remove('ckpt.pt')
save(layers, '.', 100); going = True; log.seek(0); t = threading.Thread(target=grow); t.start()
while os.statvfs('.').f_bavail * 4096 > 1_000_000: pass
try: save(layers, '.', 200); print('job_save: saved')
except Exception as e: print('job_save, step 200:', type(e).__name__, str(e)[:70])
going = False; t.join(); torch.load('step_000100.pt'); print('step 100 loads;', sorted(n for n in os.listdir('.') if 'step' in n))
