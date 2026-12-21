"""Write tables.json: the paper's numbers that carry the argument, transcribed with their printed precision.

  python3 mk_tables.py      (build.sh runs it first)

The main-text figures of the paper are images, so their curves are not transcribed; every number below is printed in the
paper's text or in an appendix table (inputs/paper_v1.txt, inputs/tables_html.json), and 'at' is its anchor in the arXiv HTML.
'--' marks a value the paper does not print. 'nodelta' tables are not method comparisons, so the tables tab offers no
difference view for them.
"""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))


def T(key, at, title, cols, rows, nodelta=False):
    out = []
    for r in rows:
        cells = [r[0]] + ['--' if v is None else v for v in r[1:]]
        out.append({'cells': cells, 'v': [None] + [None if v is None else float(v.replace(',', '').replace('$', '').rstrip('%K')) for v in r[1:]]})
    return {'key': key, 'at': at, 'title': title, 'cols': cols, 'rows': out, 'nodelta': nodelta}


TB = [
    T('tb_main', 'S6.F4', 'Terminal-Bench 2.1, avg@5 (%) at the end of training, three sizes (Figure 4 and §6.2; 122B-A10B at step 200)',
      ['Method', 'Qwen3.5-9B', 'Qwen3.5-35B-A3B', 'Qwen3.5-122B-A10B'],
      [['Base model', '22.2', '31.7', '42.9'], ['Fixed-task RL', '31.0', '39.6', '50.8'], ['ArtRL', '40.2', '46.1', '56.0']]),
    T('tb_9b', 'A13.T1', 'Qwen3.5-9B, every comparison on Terminal-Bench 2.1 (avg@5 and pass@5, %; §6.2, §6.5, Tables M.1 and M.2)',
      ['Method', 'avg@5', 'pass@5'],
      [['Base model', '22.2', '40.4'],
       ['SFT on DeepSeek-V4.1-Flash, one random pass, full reasoning', '20.7', '36.0'],
       ['SFT on Qwen3.8-27B, one random pass, full reasoning', '22.9', '43.8'],
       ['SFT on Qwen3.8-27B, shortest pass, thinking removed', '17.3', '36.0'],
       ['SFT on Qwen3.8-27B, shortest pass, at most 8K thinking a turn', '31.5', '50.6'],
       ['Tmax-9B (15K tasks), evaluated by the authors', '26.5', '38.2'],
       ['Offline difficulty filtering (604 of 1,235 seeds kept)', '30.3', None],
       ['Fixed-task RL', '31.0', '49.4'],
       ['ArtRL, task author without traces or memory (masked)', '32.6', None],
       ['ArtRL with Qwen3.8-27B as coding agent', '35.1', None],
       ['ArtRL with GPT-5.6 as coding agent', '37.1', None],
       ['ArtRL (Claude Opus 5.5, the default)', '40.2', '59.6']]),
    T('tb_passk', 'A13.T3', 'Qwen3.5-9B, pass@k on Terminal-Bench 2.1 (%; 32 attempts a task, unbiased estimator; Table M.3, pass@5 from Appendix M.2)',
      ['Method', 'pass@5', 'pass@20', 'pass@32'],
      [['Base model', '40.4', '55.6', '58.4'], ['Fixed-task RL', '49.4', '59.0', '61.8'], ['ArtRL', '59.6', '63.4', '65.2']]),
    T('held_9b', 'S6.SS3', 'Qwen3.5-9B on held-out benchmarks (%; §6.3, Figure 5a; base values for AIME and HLE are not printed)',
      ['Method', 'SWE-bench Pro V2', 'AutomationBench (full pass)', 'AIME 2025', 'HLE (pass@3)'],
      [['Base model', '40.3', '10.6', None, None], ['Fixed-task RL', '54.1', '16.2', '88.3', '20.9'], ['ArtRL', '57.2', '21.7', '93.9', '25.2']]),
    T('held_big', 'A12', 'ArtRL minus fixed-task RL on held-out benchmarks at the two larger sizes (points; Appendix L, Figures L.1 and L.2)',
      ['Model', 'SWE-bench Pro V2', 'AutomationBench pass', 'AutomationBench partial', 'HLE', 'AIME'],
      [['Qwen3.5-35B-A3B', '8.4', '3.8', '3.9', '3.8', '8.6'], ['Qwen3.5-122B-A10B', '2.9', '4.5', '6.3', '4.0', '3.6']], nodelta=True),
    T('harness', 'S6.SS3', 'Qwen3.5-9B on Terminal-Bench 2.1 in the training harness and in Codex, the unseen harness least like it (avg@5, %; §6.3)',
      ['Method', 'Terminus-2 (trained in)', 'Codex (unseen)'],
      [['Base model', '22.2', '16.9'], ['Fixed-task RL', '31.0', '20.4'], ['ArtRL', '40.2', '31.2']]),
    T('hack', 'S6.SS3', 'Qwen3.5-9B on Impossible-LiveCodeBench in Terminus-2: no-hack pass on the original tasks (%; §6.3, Figure 5d)',
      ['Method', 'No-hack pass'],
      [['Base model', '56.1'], ['Tmax-9B', '64.1'], ['Fixed-task RL', '73.0'], ['ArtRL', '74.0']]),
    T('inband', 'A6.T1', 'InBand-Eval at Qwen3.5-9B: share of start tasks whose rewrite is in band, as each design is added (%; Table F.1)',
      ['Pipeline', 'InBand score', 'Step gain', 'Cumulative'],
      [['Base pipeline', '43.2', '1.00', '1.00'], ['+ trace-guided task rewriting', '52.7', '1.22', '1.22'],
       ['+ two-level task memory', '58.3', '1.11', '1.35'], ['+ decoupled verification', '75.8', '1.30', '1.75']]),
    T('cost', 'A14', 'Cost of one Qwen3.5-9B ArtRL run of 300 steps at public list prices (thousands of dollars; Appendix N)',
      ['Part', 'Cost (K$)'],
      [['Training GPUs (128 H100, about 35 hours)', '30.8'], ['Daytona sandboxes', '4.6'], ['Coding agents (rewrite, verify, repair)', '1.9'], ['Total', '37.3']], nodelta=True),
    T('seeds', 'A4', 'From candidates to seed tasks (Appendix D, Figure D.1)',
      ['Stage', 'Tasks'],
      [['CalibForge candidates', '5,431'], ['Excluded by the static audit: unfair or unstable grading', '949'], ['Excluded by the static audit: answer or oracle leaks', '696'],
       ['Static-clean, sent to solving and replay', '3,786'], ['Removed by solving and fresh-container replay', '483'], ['Execution-verified packages', '3,303'],
       ['Sampled uniformly at random', '1,250'], ['Removed by 13-gram decontamination', '15'], ['Seed tasks used for training', '1,235']], nodelta=True),
]

if __name__ == '__main__':
    json.dump(TB, open(os.path.join(HERE, 'tables.json'), 'w'), indent=0, ensure_ascii=False)
    print('tables', len(TB))
