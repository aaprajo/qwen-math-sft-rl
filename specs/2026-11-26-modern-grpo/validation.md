# Phase 10: Modern GRPO (Arm B2) — Validation

## Automated checks
- `experiment/train/armB2.log` shows `[Step 50/50]` and no `out of memory`; `armB2-step50.pth` exists.
- `experiment/evals/armB2-500.jsonl` has 500 lines; `summarize_eval.py` agrees with `Script reported:`.
- `git status --short ch07` is empty after the run; `uv run ruff check experiment` passes.

## Manual checks
- Policy ratio differs from 1.00 on some steps (the second inner epoch is off-policy), confirming
  clipping is active, unlike Arm C.
- B2 vs Arm B (46.0%) reported with a paired test; a difference under ~3 points on 500 is noise.
- Settings, deviations (4 rollouts; 384 if used), time and memory logged in `experiment/results.md`.

## Definition of done
Arm B2 trained 50 steps, evaluated on 500, compared with Arm B, logged; Phase 10 boxes checked;
committed and merged.
