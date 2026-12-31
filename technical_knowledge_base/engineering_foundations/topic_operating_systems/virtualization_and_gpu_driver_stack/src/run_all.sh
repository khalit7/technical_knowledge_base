#!/bin/sh
# Re-run every measurement of the Advanced tab of lesson 19 (about 5 minutes; the GPU part is in the_gpu_driver_stack/src).
# Linux runs: Docker Desktop's Linux VM (kernel 5.10, arm64) with the shared image kb-os-lab:1. Containers os-virt-*, never privileged, --rm.
# macOS runs (labelled contrasts on the page): exp/host_qemu.sh and exp/hvf_exits.c, natively on the laptop.
set -e
cd "$(dirname "$0")"
B="${TMPDIR:-/tmp}/os-virt-build"; mkdir -p "$B"
R="docker run --rm --memory 1g -v $PWD/exp:/exp:ro"
$R --name os-virt-id --cpus 1 kb-os-lab:1 bash /exp/vmid.sh > raw/vmid.txt 2>&1
$R --name os-virt-ipi --cpus 4 --cpuset-cpus 1,2,3,4 kb-os-lab:1 bash /exp/ipi.sh > raw/ipi.txt 2>&1
$R --name os-virt-virtio --cpus 2 -v /data kb-os-lab:1 bash /exp/virtio.sh > raw/virtio.txt 2>&1
sh exp/host_qemu.sh > raw/host_qemu.txt 2>&1
clang -O2 -o "$B/hvf_exits" exp/hvf_exits.c -framework Hypervisor && codesign -s - -f --entitlements exp/ent.plist "$B/hvf_exits"
{ echo "### macOS host (not the VM): $(sysctl -n machdep.cpu.brand_string), macOS $(sw_vers -productVersion), Hypervisor.framework; exp/hvf_exits.c built with clang -O2, ad-hoc signed with exp/ent.plist; timer resolution 0.042 us (24 MHz)"; "$B/hvf_exits"; } > raw/hvf_macos.txt 2>&1
python3 redact.py raw
python3 gen_data.py && python3 recompute.py
