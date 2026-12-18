# Visualisation ideas: Interconnects and scaling

What the text needs: the per-direction bandwidth ladder; why a link has two numbers (alpha, beta); how a collective becomes messages and what each algorithm pays; what the network's shape does to each traffic pattern; how a link's numbers decide the parallelism plan.

## Built (score out of 5: teaching value, uses real data, not duplicated elsewhere)
1. **All-reduce, same gradients, four algorithms** (Reading s7; before/after on one input). 16.06 GB or 8 KB over 8 GPUs; ring, recursive doubling, halving-doubling, in-switch; NVLink 4, InfiniBand, or the measured laptop link. Chunks shaded by contributions held, arrows per step, counters (steps, bytes sent, clock, latency share). 5/5/5. Differs from the parent's ring animation (NVLink vs IB, one algorithm) and Distributed Training's bandwidth-only collective calculator.
2. **Measured here: ring against recursive doubling on this laptop** (Reading s7). Real PyTorch/Gloo runs at 2, 4, 8 ranks, 4 B to 16 MiB, 3 runs, min-max bars, fitted alpha-beta lines, model crossover. 5/5/5.
3. **Published nccl-tests against the model** (Reading s7 table): Bekman (H200, B200, 4x8 B200), AWS (2x p5, 2x p4de). 4/5/5.
4. **Ladder bars** (s1), **half-bandwidth table** (s2). 3/4/3.
5. **Link-intensity widget** (s9): chip x link x fraction of peak gives I, DP and FSDP break-even tokens, TP ratio for Llama 3.1 70B (the parent calculator's model). 4/4/4.
6. **Collective simulator tab**: all-reduce, all-gather, all-to-all; 2 to 16 GPUs; every link preset; step animation, all-algorithm bars, time or busbw against size with crossovers, H200 nccl-tests and laptop overlays. Checked against collsim.py on 84 cases. 5/4/5.
7. **Fabric explorer tab**: rail-optimised, top-of-rack, rail-only; all-to-all, ring, pipeline; servers, oversubscription, PXN; link classes coloured by load, switch ports as a cost proxy. Checked against fabric.py on 216 cases. 5/3/5.

## Rejected
- A separate NVLink generations chart: a table says it (and the parent's Chip atlas has per-chip links).
- Packet-level RoCE congestion animation (PFC pause trees): would be illustrative, not data; text with UEC and Meta quotes instead.
- TPU torus view: owned by the TPUs sibling.
- A DP/TP/PP step animation: Distributed Training already animates one step under nine splits; linked.

## Sources of inspiration
How To Scale Your Model (communication rooflines), nccl-tests PERFORMANCE.md, NVIDIA's NCCL tuning post (tuner crossovers), Thakur, Rabenseifner and Gropp 2005, the rail-only paper, Bekman's network chapter.

## What the methodology lacked
No rule for checking a simulator against measurements made on a different machine class; here the laptop validates the model's shape (step counts, crossover) and published cluster numbers its bandwidth term, each labelled.

## 2026-10-23 rebuild (teaching contract)
Chosen by the kind of concept, each placed beside its claim in Reading:
- **Hero: one cluster, five rungs** (static annotated diagram plus the ladder bars): the whiteboard picture of the page. Built.
- **Effective bandwidth against size** (one slider): the alpha-beta model's consequence; defaults reproduce the 1.18 of the 64 KB prediction. Built.
- **Switch against mesh** (toggle of end states): NVSwitch HGX against MI300X's direct mesh. Built.
- **RDMA stepper against the TCP path** (stepper; the captions are the static list). Built.
- **Credits against PFC pause** (static two-panel diagram). Built.
- **Topology shapes**: fat tree, torus with hop counts, dragonfly (toggle). Built; the torus view replaces the need for a separate TPU torus drawing here (the TPUs sibling keeps its Pod builder).
- **Torus collective calculator** (one slider): absorbed from Sharding and scale. Built.
- **Fabric explorer**: moved from its own tab into section 5 (it explains one mechanism).
- **Photos**: GB200 NVL72 rack (Wikimedia, CC BY-SA 4.0), InfiniBand cabling (Wikimedia, CC0), TPU v4 paper Figure 1 (CC BY 4.0).
Rejected: an animated packet-level PFC congestion tree (illustrative only; the static diagram and the UEC quotes carry it); a Frontier photo for dragonflies (the visible cables could not be confirmed as Slingshot links); a separate NVLink generations chart (the table says it).

## 2026-11-12 rollout (split layout, 3D stages v2)
- **Built, 3D**: Fig. 1 the ladder on two servers (replaces the static hero; pipes with area proportional to bandwidth, flows on the rung each step is about); Fig. 2 one server, switch against mesh, NVLS (replaces the 2D toggle); Fig. 5 each parallelism's traffic on the cluster with compute against communication bars (new: section 9 had only a table and a widget).
- **Kept 2D**: log-axis charts (ladder bars, alpha-beta curves, torus calculator, laptop measurement), the topology toggle, the Fabric explorer and link-intensity widget, the RDMA stepper, the credit diagram.
- **Rejected**: a 3D TPU torus cube (the TPU v4 paper's own Figure 1 shows it, and the TPUs sibling owns the pod builder); a 3D all-reduce ring (Streams, graphs and multi-GPU owns NCCL programming and has one; the 2D grid of chunk states shows the bytes better); linear pipe widths (HBM would be 67 times the spine's width; area keeps every rung visible).

## 2026-11-19 visual pass (3D step fixes)
- Fig. 5 (`42_js_sc_par.js`): busy at mid steps (both servers' NVLink, all sixteen rail cables and the spine at near full strength while one tier carried the traffic). Each step now lights only the tier its traffic uses: NVLink .15 and rails .35 to .7 on the NIC steps (pipeline's trickle on the faintest rails), rails .12 on the NVLink step, rails .3 under the spine for expert parallelism, idle spine boxes .08. Step count and list text unchanged.

## 2026-12-18 lesson 9 rebuild
- New: Fig. 3, Llama 3's cluster layer by layer (rack, pod at 1:1, cluster at 7:1, the job's 5.33 pods, per-GPU bars); 4 of 5: real published layout, the one picture the oversubscription convention needed.
- New: Fig. 4, hierarchical all-reduce on two p5 servers (flat ring 644 ms, NVLink levels, network level, AWS's 66.1 ms; then the latency term at 16,384 GPUs on a log axis); 4 of 5.
- Reused: Fig. 1 3D ladder (step texts rewritten for scale-up and scale-out, 7:1), Fig. 6 3D parallelism stage (now on Llama 3 405B from `IC.l9`), the RDMA stepper (setup first), the credits-against-pause card, the fabric explorer (now in section 5, as a simulation).
- Removed: old Fig. 2 (3D server, switch against mesh): the in-node story belongs to lesson 8; its text stays in Advanced A1. Three side tables that repeated the prose.
- Idea not built: a cross-pod traffic meter on Fig. 3 for each parallelism (would need the per-kind bytes per pod in the world).
