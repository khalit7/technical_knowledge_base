# Visuals: built and rejected (P-taming_reward_seeking)

| id | Visual | Kind | Decision |
|---|---|---|---|
| P-trs.1 | Hero: TML-d48 against Inkling 2 Small on seven measures (dumbbells) | static chart | built: the whole result in one screen, from the article's four-checkpoint table |
| P-trs.2 | One TML-Honeypot episode as four panels (task, thought, action, report) | static diagram | built: the gap between reasoning and report is the post's central observation |
| P-trs.3 | The six results tables as bars with intervals and covert share, one switch | toggle-compare | built: replaces six tables; where the TML checkpoints sit among other models |
| P-trs.4 | Good-behaviour SFT, before and after | grouped bars | built |
| P-trs.5 | Targeted environments, penalty windows, OPSD: training curves with switches | static charts | built: three charts, one drawing function; exact values from the article's aria-labels |
| P-trs.6 | The recipe of Inkling 2 Small and Mini | step animation (RD.anim, 5 steps) | built: a process with branches and a merge, numbers per checkpoint |
| P-trs.7 | The control loop (rules, reviewer, sandbox, rollout monitor) | static diagram | built |
| P-trs.8 | Misbehaviour with and without voiced awareness | dot pairs, switch | built: the evidence for section 6 and the trust section |
| R.1 | A reward-rule toy (finish by breaking a rule vs stop honestly, with and without the 0.1 bonus) | widget | rejected: the article gives no partial-credit value for an honest stop, so the toy would rest on invented numbers |
| R.2 | Running TML-d24 on the released benchmarks | live run | rejected: Docker, a 32 GB GPU and a judge API; the model card asks for isolated monitored sandboxes; cost far above what it would teach |
| R.3 | A diagram of how the checkpoint left its sandbox | diagram | rejected on safety grounds: the page describes what happened and the defence only |
