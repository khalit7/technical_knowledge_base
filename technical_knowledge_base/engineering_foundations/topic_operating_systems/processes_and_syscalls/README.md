# Processes: fork, exec, wait

Notion: https://app.notion.com/p/3f05c17b0d0d811e99f7cb8c15d12697 (child of Topic: operating-systems)
Site: https://khalit7.github.io/technical_knowledge_base/engineering_foundations/topic_operating_systems/processes_and_syscalls/

Interactive page: `index.html`, built from `src/` (`bash src/build.sh`; see `src/README.md`). Lesson 2 of the operating systems course: program and process, fork, two memories, exec, how a shell runs a command, wait and exit codes, zombies and orphans, processes against threads, and the three start methods of a training job's workers. Tabs: Reading, Advanced, Further reading. No video.

The Advanced tab holds what the page before the rebuild of 2026-12-31 ("Processes and the system-call API") says on this lesson's own subject: the start methods timed, two debug cases, the process as the kernel sees it (task_struct, PID and TGID, states, the running job's /proc), fork, vfork, clone and posix_spawn with measured costs against parent size (including NumPy's huge pages), what exec keeps, exit, wait, zombies, orphans and subreapers (with the process-tree simulator checked against OSTEP's fork.py), rlimits and credentials, start methods by Python version and the DataLoader worker lifecycle. Three 3D stages: the job, fork, exec. System calls in depth moved to lesson 1, descriptors and pipes to lesson 3, and signals, PID 1, process groups, torchrun's shutdown and preemption to lesson 4 (2026-12-31).
