# Lesson 19, Virtual machines: plan

Question: how can a whole kernel run as a guest? Slogan: a container shares the kernel; a virtual machine brings its own.
Puzzle: a kernel in a virtual machine crashes and the program on the PC goes on counting (first half solved in section 1, second half in section 2).

| # | Core idea | Worked instance | Evidence (lesson19/out) |
|---|---|---|---|
| 1 | Host, guest, hypervisor | the process that is a machine: its threads and its memory | crash, see_*, uname_container, count1 (first lines) |
| 2 | VM exit | the switch host or guest and the list: what stays, what exits; tiny_vm.py: 100,000 rounds, four VM exits; stepper of 6 | ../raw/exits.txt, count1, tiny, tiny_why |
| 3 | Price of a VM exit | cpuid on the PC and in the guest; six pieces of work counted | cost_pc*, cost_guest*, count1, count2 |
| 4 | Memory twice | address 134: 634 for the guest, 234 really; stepper of 4; the 24 reads | small_machine.py 19, ../raw/far_boots.txt |
| 5 | Pretend devices and virtio | 1,000 reads from two disks; one read in 5 steps | count1, virtio |
| 6 | Passthrough and the IOMMU | 634 and 834, said by a GPU; when the IOMMU must be off | iommu, iommu_type; documentation |
| 7 | Stolen time | two guests on one CPU, three rounds | steal, detect_*, see_* |
| 8 | Small virtual machines | container, small, usual in one table | start*, boot*; Firecracker's specification |

Tempting wrong ideas: a virtual machine imitates every instruction; system calls in a guest are slow; a guest frame is a real frame; the IOMMU makes the GPU slow and should always be off; 100% in top means the CPU is mine; a virtual machine has no holes.
Not here: limits and filters of containers (18); what happens between a CUDA call and the card, sharing a GPU (20).
Next: lesson 20, the GPU driver.
