# Phase 10: Modern GRPO (Arm B2) — Plan

1. Preflight: no GPU job; ≥ 6 GB disk; `7_7_improvements/` has no `logs/` or `checkpoints/`.
2. 5-step check (from `ch07/03_rlvr_grpo_scripts_advanced/`):
   `RUN_MPS_GRAD_CKPT=1 RUN_MPS_PAD_TO=128 run_mps.py 7_7_improvements/olmo3_style.py --steps 5 --num_rollouts 4 --max_new_tokens 512 --show_eta`
   → `experiment/train/armB2-check5-512.*`. Record peak memory, swap, seconds per step; project 50 steps.
   If it OOMs or swaps heavily, repeat at 384.
3. Full run, detached: `experiment/phase10.sh` (train 50 steps, move outputs, then
   `eval_arm.sh armB2-500 base 500 2048 experiment/train/armB2-step50.pth`).
   **Amended 2026-11-26 (attempt 1 killed at step 25, 92 min):** MPS memory grew to 26 GB (24 GB Mac),
   swap filled the disk, and steps averaged 214 s, so 50 steps would also have hit the 3-hour kill.
   Attempt 2: `experiment/phase10_segments.sh` runs the same training through `experiment/b2_segment.py`
   in 5-step segments, one process each (resets the MPS leak; resumable), carrying weights and AdamW
   state forward; then evaluates 500 in two chunks with `experiment/eval_chunks.sh` (0–250, 250–500).
   Attempt 1's outputs are kept as `experiment/train/armB2-killed25*`.
4. Analyse: reward per 10 steps; step time and implied retries; zero-gradient steps; B2 vs B on 500
   (overall, McNemar, by level); log in `experiment/results.md`.
5. Close: check the Phase 10 boxes, commit on `phase-10-modern-grpo`, merge, delete the branch.
