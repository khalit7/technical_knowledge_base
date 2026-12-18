"""check_l3.py: the lesson's (Reading tab's) hand-written numbers against out/l3_numbers.json (src/lesson_numbers.py).

  python3 src/check/check_l3.py      (after bash src/build.sh; stdlib only)

Each check builds the sentence fragment from the numbers file and looks for it in the built Reading tab; a number
changed in the data without the prose (or the reverse) is reported. Exit status 1 on any problem.
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
O = json.load(open(os.path.join(HERE, "../out/l3_numbers.json")))
page = open(os.path.join(HERE, "../../index.html")).read()
read = page[page.index('id="t-read"'):page.index('id="t-adv"')]
f0 = lambda v: f"{round(v):,}"
f1 = lambda v: f"{v:.1f}"
S, LA, DR, E, T, P, G = O["sizes"], O["lat"], O["dram"], O["energy"], O["token"], O["pub"], O["gb202"]
sw = O["sweep_pts"]
checks = [
    "1,563 GB/s is about 49 billion sectors a second",
    f"about as much energy as {E['dram_over_flop']} FLOPs.</b> From the board figures: {E['dram']['pj']} pJ a byte from DRAM ({E['dram_pj_per_bit']} a bit), {E['dram_over_l2']} times a byte from the L2 and {E['dram_over_l1']} times a byte from the L1",
    f"the ratios barely move ({E['ratios_less_run_idle']['l2']}, {E['ratios_less_run_idle']['l1']} and {E['ratios_less_run_idle']['flop']})",
    f"({round(E['matmul']['tflops'])} trillion FLOPs against {f0(E['dram']['gbps'])} billion bytes)",
    "131 times more units a second",
    f"&times; {O['gran_seq32_over_rand32']} (553 against",
    f"{f0(O['l2_gbps'])} GB/s",
    f"{f0(O['dram_plateau_gbps'])} GB/s",
    f"{LA['l1']['ns']} ns ({LA['l1']['cycles']} clocks)",
    f"{LA['l2']['ns']} ns ({LA['l2']['cycles']} clocks)",
    f"{LA['dram']['ns']} ns ({LA['dram']['cycles']} clocks)",
    f"runs {O['l2_over_dram']} times slower",
    f"delivers {f0(O['gran_4b_ratio'])} times fewer",
    f"At 96 KiB a step takes {O['chase_96kib_ns']} ns",
    "{}, {}, {} and {} ns at 64, 80, 96 and 112 MiB".format(*[O["chase_transition"][k] for k in ("65536", "81920", "98304", "114688")]),
    f"answers {f0(LA['dram_over_l1'])} times more slowly",
    f"{O['l1_plateau_range_tbps'][0]} to {O['l1_plateau_range_tbps'][1]} TB/s",
    f"reads {O['l1run_l2_tbps'][0]:.2f} to {O['l1run_l2_tbps'][1]:.2f} TB/s; this lesson quotes",
    f"{f0(sw['96'])} GB/s at 96 MiB, {f0(sw['104'])} at 104 MiB, {f0(sw['112'])} at 112 MiB, {f0(sw['128'])} at 128 MiB",
    f"hold {S['onchip_mib']} MiB ({S['onchip_mb']} MB)",
    f"{f0(S['dram_over_onchip'])} times more, and only {S['onchip_pct']}%",
    f"{G['transistors_b']} billion transistors on {G['die_mm2']} mm",
    f"about {G['l2_cell_transistors_b']} billion transistors for the bit cells alone at six per bit: {G['l2_cell_share_pct']}%",
    f"{G['dram_cells_b']} billion cells of six transistors",
    f"about {G['sram_dram_over_gpu']} times the whole GPU",
    f"the 96 MiB enabled, {G['l2_96_cell_transistors_b']} billion, {G['l2_96_share_pct']}%",
    f"{E['idle_w_run']} W, the median of a 3-second window",
    f"with the SMs at {f0(E['idle_mhz_run'])} MHz",
    f"reached about {E['l1_trace_max_w']} W only briefly",
    f"({E['token_j_less_run_idle']} J with the idle taken off)",
    f"(553 against {f0(O['gran_seq32_gbps'])} GB/s)",
    f"run {O['gran_seq4_below_seq8up_pct']}% below the larger pieces",
    f"would be {f0(O['gran_dram_bytes_if_line_gbps'])} GB/s, more than the 1,792",
    f"readings were both {O['gran_power_last2_w'][0]} W",
    f"{P['h100_onchip_pct']}% of its memory is SRAM, against {S['onchip_pct']}%",
    f"4-byte pieces deliver {f0(O['gran'][0][1])} GB/s of useful bytes",
    f"32-byte reads deliver {f0(O['gran'][3][1])} GB/s, a third of the in-order rate",
    f"{DR['bus_bits']} &times; {DR['gbps_per_pin']} / 8 = {f0(DR['datasheet_gbps'])} GB/s",
    f"sum over 4 GiB) reaches {f0(DR['read_gbps'])} GB/s, {DR['read_frac']}% of the datasheet's peak, at {f0(DR['read_mhz'])} MHz",
    f"{f0(DR['copy_gbps'])} GB/s, {DR['copy_frac']}%",
    f"= {DR['inflight_kb']} KB on their way at every moment, about {DR['inflight_kb_per_sm']} KB per SM",
    f"{f0(E['dram']['gbps'])} GB/s</td><td class=\"n\">{E['dram']['w']} W</td><td class=\"n\">{f0(E['dram']['mhz'])}</td><td class=\"n\">{E['dram']['pj']} pJ/B",
    f"{f0(E['l2']['gbps'])} GB/s</td><td class=\"n\">{E['l2']['w']} W</td><td class=\"n\">{f0(E['l2']['mhz'])}</td><td class=\"n\">{E['l2']['pj']} pJ/B",
    f"{f0(E['l1']['gbps'])} GB/s</td><td class=\"n\">{E['l1']['w']} W</td><td class=\"n\">{f0(E['l1']['mhz'])}</td><td class=\"n\">{E['l1']['pj']} pJ/B",
    f"{E['matmul']['tflops']} TFLOP/s</td><td class=\"n\">{E['matmul']['w']} W (cap)</td><td class=\"n\">{f0(E['matmul']['mhz'])}</td><td class=\"n\">{E['matmul']['pj']} pJ/FLOP",
    f"{E['dram_w_share_of_matmul']}% of what the matmul drew",
    f"= {E['token_j']} J for the reads alone",
    f"That is {T['l2_ratio']} times the L2",
    f"= {T['measured_floor_ms']} ms ({T['datasheet_floor_ms']} ms at the datasheet",
    f"takes {T['graph_ms']:.2f} ms, {T['graph_over_floor']} times the floor",
    f"{P['rubin_over_bench']} times the bench",
    f"for {P['h100_over_bench']} times the bench's bandwidth",
    f"each pin at about {P['rubin_pin_8']} Gb/s",
    f"about {P['h100_mem_w']} W on memory, and Rubin's {P['rubin_tbps']} TB/s about {P['rubin_mem_w']} W",
    f"at 640 pJ against 3.7 pJ for a 32-bit float multiply, {P['horowitz_ratio']} times",
]
bad = 0
for c in checks:
    if c not in read:
        print("MISSING in Reading:", c); bad += 1
print(f"{len(checks)} lesson number checks, {bad} problems")
sys.exit(1 if bad else 0)
