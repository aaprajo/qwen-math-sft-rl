# Phase 10: Modern GRPO (Arm B2) — Plan

1. Preflight: no GPU job; ≥ 6 GB disk; `7_7_improvements/` has no `logs/` or `checkpoints/`.
2. 5-step check (from `ch07/03_rlvr_grpo_scripts_advanced/`):
   `RUN_MPS_GRAD_CKPT=1 RUN_MPS_PAD_TO=128 run_mps.py 7_7_improvements/olmo3_style.py --steps 5 --num_rollouts 4 --max_new_tokens 512 --show_eta`
   → `experiment/train/armB2-check5-512.*`. Record peak memory, swap, seconds per step; project 50 steps.
   If it OOMs or swaps heavily, repeat at 384.
3. Full run, detached: `experiment/phase10.sh` (train 50 steps, move outputs, then
   `eval_arm.sh armB2-500 base 500 2048 experiment/train/armB2-step50.pth`).
4. Analyse: reward per 10 steps; step time and implied retries; zero-gradient steps; B2 vs B on 500
   (overall, McNemar, by level); log in `experiment/results.md`.
5. Close: check the Phase 10 boxes, commit on `phase-10-modern-grpo`, merge, delete the branch.
