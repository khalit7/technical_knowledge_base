"""Lesson 11, section 6 (2026-12-31): lesson 3's trafilatura cut (2.9 to 5.1 passes) set beside section 5's 4-pass cost.
Lesson 3's C4 bits per byte (two-seed means): full set 1.3966 read 2.9 times, cut set 1.4494 read 5.1 times.
Section 5's numbers are read from data/l11_data.json.
Spread: each cost is a gap whose spread under the course rule is the per-run C4 floor 0.0114 (the lesson 9 ruling);
the difference between two independent costs has about 1.4 (sqrt 2) times that, 0.0161."""
import json, math, os
SRC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = json.load(open(os.path.join(SRC, "data", "l11_data.json"))); V = D["verdicts"]
RS = 15.387756
val = lambda E: (1 + RS * (1 - math.exp(-(E - 1) / RS))) / E
l3 = 1.4494 - 1.3966; ours = V["4_bpb_c4_domains"]["gap"]; floor = 0.0114
print(f"D' value: 2.9 passes {val(2.9):.3f}, 5.1 passes {val(5.1):.3f}, 4 passes {val(4):.3f}, 1 pass 1.000")
print(f"lesson 3 cost {l3:.4f}; section 5 at 4 passes {ours:.4f}; ratio {l3 / ours:.2f}; gap {l3 - ours:.4f}")
sp = math.hypot(floor, floor)
print(f"spread of a gap between two differences, each at least the C4 floor {floor}: {sp:.4f}; gap in those spreads {(l3 - ours) / sp:.2f}")
