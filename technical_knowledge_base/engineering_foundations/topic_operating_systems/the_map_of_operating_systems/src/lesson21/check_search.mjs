// The search box of Look up, in a browser: real messages, pasted whole, and plain words must find their row. Each case: what is typed, a piece of the first cell of the row that must be shown.
// Messages from the lessons' Reading tabs and from the recorded runs (lesson21/out, src/debug/raw). usage: node lesson21/check_search.mjs
import { createRequire } from 'node:module'; import path from 'node:path'; import { fileURLToPath } from 'node:url';
const here = path.dirname(fileURLToPath(import.meta.url)), puppeteer = createRequire(path.resolve(here, '../../../../../../html_utils/package.json'))('puppeteer');
const C = [
  ['RuntimeError: unable to allocate shared memory(shm) for file </torch_8_4101873920_1>: No space left on device (28)', 'with room on the disk'],
  ['RuntimeError: DataLoader worker (pid(s) 14) exited unexpectedly', 'DataLoader worker exited unexpectedly'],
  ['RuntimeError: DataLoader worker (pid 123) is killed by signal: Bus error. It is possible that dataloader\'s workers are out of shared memory.', 'Bus error'],
  ['RuntimeError: DataLoader worker (pid 975) is killed by signal: Killed.', 'is killed by signal: Killed'],
  ['RuntimeError: DataLoader worker (pid 975) is killed by signal: Terminated.', 'is killed by signal: Terminated'],
  ['torch.OutOfMemoryError: CUDA out of memory. Tried to allocate 2.00 GiB. GPU 0 has a total capacity of 31.36 GiB', 'CUDA out of memory'],
  ['numpy._core._exceptions._ArrayMemoryError: Unable to allocate 1.00 TiB for an array with shape (1099511627776,) and data type uint8', 'MemoryError'],
  ['BlockingIOError: [Errno 11] Resource temporarily unavailable', 'Resource temporarily unavailable'], ['RuntimeError: can\'t start new thread', 'Resource temporarily unavailable'], ['RuntimeError: can\u2019t start new thread', 'Resource temporarily unavailable'],
  ['OSError: [Errno 24] Too many open files: \'/work/samples/124.bin\'', 'Too many open files'], ['Segmentation fault (core dumped)', 'Segmentation fault'],
  ['RuntimeError: PytorchStreamReader failed reading zip archive: failed finding central directory. This is an internal miniz error.', 'failed finding central directory'],
  ['OSError: [Errno 12] Cannot allocate memory', 'MemoryError'], ['PermissionError: [Errno 13] Permission denied: \'/data/run7\'', 'Permission denied'], ['PermissionError: [Errno 1] Operation not permitted', 'Operation not permitted'],
  ['FileNotFoundError: [Errno 2] No such file or directory: \'config.yaml\'', '[Errno ...]'], ['OSError: [Errno 22] Invalid argument', 'Invalid argument'], ['RuntimeError: basic_ios::clear: iostream error', 'iostream error'],
  ['RuntimeError: [enforce fail at inline_container.cc:672] . unexpected pos 3151680 vs 3151632', 'shows 100%'], ['OSError: [Errno 28] No space left on device: \'ckpt.pt.tmp\'', 'shows 100%'], ['ConnectionRefusedError: [Errno 111] Connection refused', 'from the container to a server'],
  ['OSError: [Errno 30] Read-only file system: \'/out.txt\'', 'Read-only file system'], ['socket.gaierror: [Errno -3] Temporary failure in name resolution', 'name resolution'], ['RuntimeError: Found no NVIDIA driver on your system.', 'driver version is insufficient'],
  ['sh: 1: trainer: command not found', '127'], ['exit code 137', 'exit code 137'],
  ['stuck', 'stands still'], ['hangs', 'stands still'], ['hang', 'stands still'], ['zombie', 'state Z'], ['swap', 'a hundred times'], ['leak', 'VmRSS'], ['slow', 'slow in the container'], ['killed', 'exit code 137'], ['shm', 'with room on the disk'], ['', '']];
const b = await puppeteer.launch({ headless: 'shell', executablePath: process.env.CHROME_PATH || undefined }), p = await b.newPage(); await p.goto('file://' + path.resolve(here, '../../index.html')); let miss = 0;
await p.$eval('button[data-t=t-look]', e => e.click());
const find = q => p.$eval('#lk-q', (e, q) => { e.value = q; e.dispatchEvent(new Event('input')); return [document.getElementById('lk-n').textContent, [...document.querySelectorAll('#lk-sym tbody tr')].filter(r => r.getClientRects().length).map(r => r.cells[0].textContent)] }, q);
for (const [q, want] of C) { const [n, r] = await find(q), ok = r.some(x => x.includes(want)); miss += !ok; console.log(ok ? 'ok  ' : 'MISS', n, '|', q.slice(0, 90)) }
const [n0, r0] = await find('xylophone'), msg = await p.$eval('#lk-none', e => !e.hidden && /decision tree/.test(e.textContent)); if (r0.length || !msg) { miss++; console.log('MISS a word that is nowhere:', n0) }
console.log(C.length + 1, 'searches,', miss, 'misses'); await b.close(); process.exit(miss ? 1 : 0);
