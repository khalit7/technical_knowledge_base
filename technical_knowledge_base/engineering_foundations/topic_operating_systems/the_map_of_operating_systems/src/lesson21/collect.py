"""Collects the "If you see this, look there" tables from the Reading tabs of all lessons into lookup_rows.json, as [what you see, likely cause, what decides].
usage: python3 collect.py          writes lookup_rows.json (then look at lookup.py: a new row needs a group)
       python3 collect.py check    stops if a lesson's table has changed since"""
import json, os, re, sys
H = os.path.dirname(os.path.realpath(__file__)); T = H + '/../../../'
DIRS = '. system_calls processes_and_syscalls file_descriptors_and_pipes signals_and_clean_stops scheduling_and_cpu_time the_fair_scheduler cpu_budget_of_a_job virtual_memory page_faults_mmap_and_copy_on_write out_of_memory memory_allocators concurrency waiting_and_deadlock event_driven_io storage_and_file_systems surviving_a_crash containers_and_isolation limits_and_sandboxes virtualization_and_gpu_driver_stack the_gpu_driver_stack'.split()
def main():
    rows = {}
    for n, d in enumerate(DIRS):
        s = open(f'{T}{d}/index.html').read(); a = s.find('If you see this, look there</h3>')
        if a < 0: continue
        t = s[a:s.index('</table>', a)]; head = re.findall(r'<th[^>]*>(.*?)</th>', t)
        for i, r in enumerate(re.findall(r'<tr[^>]*>(.*?)</tr>', t[t.index('<tbody>'):], re.S)):
            c = [x.strip() for x in re.findall(r'<td[^>]*>(.*?)</td>', r, re.S)]; assert len(c) == 3, (n, r)
            rows[f'{n}.{i}'] = c if head[1] != 'look at' else [c[0], c[2], c[1]]
    f = H + '/lookup_rows.json'
    if sys.argv[1:] == ['check']:
        old = json.load(open(f)); bad = [k for k in rows.keys() | old.keys() if rows.get(k) != old.get(k)]; print(len(rows), 'rows,', len(bad), 'changed', *bad); sys.exit(bool(bad))
    json.dump(rows, open(f, 'w'), indent=0, ensure_ascii=False); print(len(rows), 'rows of', len({k.split('.')[0] for k in rows}), 'lessons')

if __name__ == '__main__': main()
