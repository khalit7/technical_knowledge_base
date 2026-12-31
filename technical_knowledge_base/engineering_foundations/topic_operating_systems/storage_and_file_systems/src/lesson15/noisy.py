import time
log = open('/mnt/logs/train.log', 'wb', buffering=0)
log.write(b'loss 0.71\n' * 7_000_000)      # 70 MB of log
print('still training', flush=True)
time.sleep(600)
