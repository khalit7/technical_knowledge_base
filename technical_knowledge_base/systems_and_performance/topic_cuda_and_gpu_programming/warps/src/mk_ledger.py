"""Writes ledger.json: the units about warps and divergence that lesson 3 takes over from the course root's page of October 2026 (ids are the root ledger's), with where each now lives. Run once more after a change of wording; then html_utils/ledger.py check."""
import json, os
H = os.path.dirname(os.path.realpath(__file__)); L = json.load(open(H + '/../../src/ledger.json')); U = {u['id']: u for u in L}
K = {59: ('core', 'one instruction for all 32, and each thread carries it out with its own numbers'), 60: ('depth', 'the idea is close to simd'), 61: ('core', 'after the second one, the lanes no longer agree'),
 62: ('core', 'the lanes that do not belong there are switched off and wait'), 63: ('core', 'the lanes of one warp want different arms'), 64: ('depth', 'each thread has its own program counter and call stack'),
 65: ('core', 'each column is a lane, each row one instruction for the warp'), 67: ('depth', '1.86'), 68: ('core', 'is the sum of all arms that at least one of its lanes takes'), 69: ('depth', 'the bill is the sum of the arms, however many there are'),
 70: ('depth', 'so the rule is not special to nvidia'), 71: ('depth', 'mixture-of-experts routing'), 72: ('core', 'only the warp in which the numbers end is mixed'), 73: ('depth', 'derived__avg_thread_executed'),
 340: ('core', 'it gets one instruction at a time'), 341: ('core', 'write the kernel with the if that says what you mean'), 342: ('core', 'to fetch an instruction and find out what it means takes circuits'), 343: ('core', 'then the warp goes through both arms, one after the other'),
 344: ('core', 'it is switched off and waits'), 345: ('core', 'two different warps can do that. two lanes of one warp cannot'), 346: ('depth', 'one row per instruction, one square per lane'), 347: ('depth', 'one row per instruction, one square per lane'), 348: ('depth', 'active mask'),
 349: ('depth', 'for the 64 threads of two warps'), 350: ('core', 'time runs down'), 351: ('depth', 'the question of the if'), 352: ('depth', '"every second thread" splits both warps'), 354: ('depth', '3 + 4 + 4 + 1 = 12 instructions for each, 24 together'),
 355: ('depth', '3 + 4 + 1 = 8 for each, 16 together'), 356: ('depth', 'the same 64 threads do the same arithmetic'), 357: ('depth', '512 of 24 × 32 = 768 places have work, 67 %'), 358: ('depth', 'the same effect on an apple card'), 359: ('depth', 'so the rule is not special to nvidia'),
 360: ('depth', 'could not wait for each other'), 361: ('depth', '__syncwarp()'), 362: ('core', 'the compiler leaves the jump out'), 363: ('depth', 'without a jump in machine code'), 364: ('depth', 'dense matmuls and kernels that treat each number alike'),
 365: ('depth', 'mixture-of-experts routing'), 366: ('depth', 'ask per warp or per thread block, not per thread'), 367: ('depth', 'approximately half of the blocks for large sequence length'), 368: ('depth', 'derived__avg_thread_executed'),
 482: ('core', 'where did the idle lanes go in your profile?'), 483: ('core', 'does an if always cost?'), 484: ('core', 'same work per thread, twice the work per warp'), 485: ('depth', '(threadidx.x / 32) % 2 == 0')}
FAT = {58: 'the sliders are lesson 2; the word SIMT is unit 60 (Advanced, A2)', 66: 'a guessing question; its answer is unit 67', 353: 'a guessing question; its answer is units 354 to 357'}
out = []
for i in list(range(58, 74)) + list(range(340, 369)) + list(range(482, 486)):
    u = dict(U[i]); u.update(where='', note='taken over from the course root, unit %d' % i)
    if i in FAT: u.update(label='fat', key='', note=FAT[i])
    else: u['label'], u['key'] = K[i]
    out.append(u)
json.dump(out, open(H + '/ledger.json', 'w'), indent=1, ensure_ascii=False); print(len(out), 'units')
