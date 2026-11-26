# Phase 7: RL Only (Arm B) — Validation

## Automated checks
- `experiment/train/armB-rl.log` shows `[Step 50/50]`, no `out of memory`; `armB-rl-step50.pth` exists.
- `experiment/evals/armB-rl-{100,500}.jsonl` have 100 and 500 lines; `summarize_eval.py` agrees with
  the `Script reported:` line.
- `git status --short ch06` is empty after the run; `uv run ruff check experiment` passes.

## Manual checks
- Accuracy above base (18.0% on the first 100); the author's chapter 6 run is the rough reference.
- First 100 records of `armB-rl-500` match `armB-rl-100` (deterministic greedy eval).
- Train time, peak memory, accuracy, length and cut-off rate logged in `experiment/results.md`.

## Definition of done
Arm B trained 50 steps, evaluated on 500, logged; Phase 7 boxes checked; committed and merged.
