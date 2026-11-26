# Phase 8: SFT → RL (Arm C) — Validation

## Automated checks
- `experiment/train/armC-sft-rl.log` shows `[Step 50/50]`, no `out of memory`; `armC-sft-rl-step50.pth` exists.
- `experiment/evals/armC-sft-rl-{100,500}.jsonl` have 100 and 500 lines; `summarize_eval.py` agrees with
  the `Script reported:` line; the first 100 records of the 500 run match the 100 run.
- `git status --short ch07` is empty; `uv run ruff check experiment` passes.

## Manual checks
- Reward not stuck near zero; if it is, logged as a limitation.
- Accuracy, length and cut-off rate compared with Arm A on the same problems (C vs A is the main question).
- Train time, peak memory and eval numbers logged in `experiment/results.md`; Arm C's row filled in.

## Definition of done
Arm C trained 50 steps from Arm A, evaluated on 500, logged; Phase 8 boxes checked; committed and merged.
