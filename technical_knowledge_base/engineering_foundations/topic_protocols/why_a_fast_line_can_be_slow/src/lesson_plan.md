# Lesson plan: Why a fast line can be slow (lesson 3)

- **Question**: 5 MB on a line of 50 Mbit/s should need 0.8 s. Why 1.25 s, and 6.41 with one harmless setting?
- **Answer**: one window per trip; slow start; and which of four limits (trips, window, losses, line) holds.
- **Before**: lesson 2 (confirmations, sending again, timer). **After**: lesson 4 (names).
- **Core ideas**: latency and bandwidth; the window; one window per trip; bandwidth-delay product; slow start; congestion control; Nagle and delayed confirmation; several connections or a shorter way.
- **Each section**: a small case by hand, a run, a finding, a tempting wrong idea where there is one.
- **Interview**: latency against bandwidth; one connection to another continent; slow start; 50 GB of weights; what a loss does; 40 ms extra.
- **Left to others**: disks (storage pages), several requests on one connection (lesson 9), copies nearby as a service, networks of clusters.
