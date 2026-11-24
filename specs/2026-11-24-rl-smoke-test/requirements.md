# Phase 4: RL Smoke Test (Arm B, 10 steps) — Requirements

## Scope
In: 10 GRPO steps of `ch06/02_rlvr_grpo_scripts_intro/rlvr_grpo_original_no_kl.py` from the base
model; measure seconds per step and memory; project the 50-step run time.
Out: evaluating the 10-step checkpoint; the real 50-step run (Phase 7).

## Decisions
- `--steps 10 --num_rollouts 4 --max_new_tokens 512 --show_eta`: RUN_PLAN's memory-safe setting
  (≈12.8 GB per the repo) on a 24 GB Mac.
- **Book logs stay untouched.** The script appends to tracked author logs
  `ch06/02_rlvr_grpo_scripts_intro/logs/rlvr_grpo_original_no_kl_metrics.{csv,txt}`. Before the run,
  delete those two files so the script writes fresh ones; after the run, move them to
  `experiment/train/armB-smoke10-metrics.{csv,txt}` and `git checkout --` the originals.
- The 10-step checkpoint (`checkpoints/rlvr_grpo_original_no_kl/qwen3-0.6B-rlvr-grpo.pth`) is moved
  to `experiment/train/armB-smoke10.pth` (git-ignored) so Phase 7 cannot pick it up by mistake.

## Context
`specs/tech-stack.md` (output paths, CUDA-only memory reporting); Phase 3 measurement convention
in `experiment/results.md`. First run downloads `math_train.json`.
